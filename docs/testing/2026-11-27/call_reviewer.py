from pathlib import Path
import argparse,hashlib,json,time,datetime,sys
import yaml,httpx
from openai import OpenAI

parser=argparse.ArgumentParser()
parser.add_argument('model',choices=['kimi-k3','glm-5.3'])
parser.add_argument('--phase',default='initial')
parser.add_argument('--input',default='review-input.md')
parser.add_argument('--max-tokens',type=int,default=14000)
parser.add_argument('--no-thinking',action='store_true')
parser.add_argument('--reasoning-effort',choices=['low','high','max'])
args=parser.parse_args()
base=Path(__file__).resolve().parent
class Loader(yaml.SafeLoader): pass
Loader.add_constructor(None,lambda loader,node:None)
dsh=Path.home()/'.dsh'
cfg=yaml.load((dsh/'profiles/desktop/cordis.patch.yml').read_text(encoding='utf-8-sig'),Loader=Loader)
p=next(x['config']['providers']['bailian'] for x in cfg if 'bailian' in (x.get('config') or {}).get('providers',{}))
creds=yaml.safe_load((dsh/'.credentials.yaml').read_text(encoding='utf-8-sig'))
def lookup(x):
    if isinstance(x,dict):
        if isinstance(x.get(p['apiKeyEnv']),str): return x[p['apiKeyEnv']]
        for v in x.values():
            k=lookup(v)
            if k:return k
    return None
key=lookup(creds)
assert key,'Configured credential unavailable'
assert args.model in {x['id'] for x in p['models']},'Model absent from configured provider'
prompt=(base/args.input).read_text(encoding='utf-8')
start=time.time()
record={'provider':'DSH desktop / bailian','requested_model':args.model,'phase':args.phase,'input_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'running'}
output=base/f'{args.phase}-{args.model}.json'
def save(): output.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save()
try:
    client=OpenAI(base_url=p['baseURL'],api_key=key,max_retries=0,timeout=httpx.Timeout(600,connect=30))
    body={'enable_thinking':not args.no_thinking} if args.model=='kimi-k3' else {}
    options={'reasoning_effort':args.reasoning_effort} if args.reasoning_effort else {}
    record['request_options']={'max_tokens':args.max_tokens,**body,**options}
    chunks=client.chat.completions.create(model=args.model,messages=[{'role':'user','content':prompt}],max_tokens=args.max_tokens,stream=True,stream_options={'include_usage':True},extra_body=body,**options)
    content=[];reasoning_chars=0;seen_models=set();seen_ids=set()
    for chunk in chunks:
        if chunk.model:seen_models.add(chunk.model)
        if chunk.id:seen_ids.add(chunk.id)
        if chunk.usage:record['usage']=chunk.usage.model_dump()
        for choice in chunk.choices:
            if choice.delta.content:content.append(choice.delta.content)
            reasoning_chars+=len(getattr(choice.delta,'reasoning_content',None) or '')
            if choice.finish_reason:record['finish_reason']=choice.finish_reason
    record.update({'content':''.join(content),'reported_models':sorted(seen_models),'request_ids':sorted(seen_ids),'reasoning_char_count':reasoning_chars,'status':'completed' if content and record.get('finish_reason')=='stop' else 'incomplete'})
    (base/f'{args.phase}-{args.model}.md').write_text(record['content'],encoding='utf-8')
except Exception as e:
    record.update({'status':'error','error_type':type(e).__name__,'http_status':getattr(e,'status_code',None)})
    if hasattr(e,'body') and isinstance(e.body,dict):record['provider_error_code']=e.body.get('code') or e.body.get('error',{}).get('code')
finally:
    record['elapsed_seconds']=round(time.time()-start,2);save()
    print(json.dumps({k:v for k,v in record.items() if k!='content'},ensure_ascii=False),flush=True)
if record['status']!='completed': sys.exit(1)
