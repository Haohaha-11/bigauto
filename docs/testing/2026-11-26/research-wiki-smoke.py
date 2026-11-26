import json
import subprocess
import sys
from pathlib import Path
base=Path.cwd(); out=base.parent/'reports'; root=out/'research-wiki-fixture'
script=base/'third_party/aris/tools/research_wiki.py'
commands=[['init',str(root)],['ingest_paper',str(root),'--title','Synthetic Evidence Fixture','--authors','Test Author','--year','2025','--venue','TEST-ONLY','--external-id-doi','10.0000/test-only'],['ingest_paper',str(root),'--title','Synthetic Evidence Fixture','--authors','Test Author','--year','2025','--venue','TEST-ONLY','--external-id-doi','10.0000/test-only'],['ingest_paper',str(root),'--title','Incomplete fixture']]
results=[]
for args in commands:
 r=subprocess.run([sys.executable,str(script),*args],capture_output=True,text=True,encoding='utf-8',errors='replace')
 results.append({'args':args,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
assert [r['exit_code'] for r in results[:3]]==[0,0,0]
assert results[3]['exit_code']!=0
assert len(list((root/'papers').glob('*.md')))==1
assert 'Synthetic Evidence Fixture' in (root/'query_pack.md').read_text(encoding='utf-8')
assert 'skipped existing' in (root/'log.md').read_text(encoding='utf-8')
(out/'research-wiki-smoke.json').write_text(json.dumps({'fixture_only':True,'network_used':False,'page_count':1,'passed':True,'commands':results},ensure_ascii=False,indent=2),encoding='utf-8')
print('Wiki CLI: init, ingest, repeat dedup, missing-metadata rejection, query-pack and log passed')
