import base64
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
BASH=Path('C:/Program Files/Git/bin/bash.exe')

def bash_path(path):
    value=str(path).replace('\\','/')
    return '/' + value[0].lower() + value[2:] if len(value)>1 and value[1]==':' else value

@unittest.skipUnless(BASH.exists(), 'Git Bash required for batch shell tests')
class BatchTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        self.figure=self.root/'figure space'; self.figure.mkdir()
        (self.figure/'prompt.txt').write_text('Draw three candidates.',encoding='utf-8')
        buf=io.BytesIO(); Image.new('RGB',(20,20),'blue').save(buf,format='PNG')
        self.png=buf.getvalue(); self.mock=self.root/'mock.sh'
    def tearDown(self): self.temp.cleanup()
    def fake(self,mode='valid'):
        data=base64.b64encode(self.png).decode()
        if mode=='valid': body=f"for n in 1 2 3; do printf '%s' '{data}' | base64 -d > candidate-$n.png; done"
        elif mode=='text': body="for n in 1 2 3; do printf 'not an image' > candidate-$n.png; done"
        elif mode=='partial': body=f"printf '%s' '{data}' | base64 -d > candidate-1.png"
        else: body='exit 7'
        self.mock.write_text('#!/usr/bin/env bash\nprintf "run\\n" >> calls.txt\n'+body+'\n',encoding='utf-8')
    def run_batch(self,*args):
        env=os.environ.copy();env['CODEX_BIN']=bash_path(self.mock);env['PYTHON_BIN']=sys.executable.replace('\\','/')
        return subprocess.run([str(BASH),str(ROOT/'tools/imagegen_batch.sh').replace('\\','/'),*map(str,args),str(self.figure).replace('\\','/')],env=env,capture_output=True,text=True,encoding='utf-8')
    def test_text_named_png_must_fail(self):
        self.fake('text'); result=self.run_batch()
        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
        self.assertFalse((self.figure/'.imagegen-prompt.sha256').exists())
    def test_valid_images_skip_then_changed_reference_regenerates(self):
        self.fake();ref=self.root/'reference.png';ref.write_bytes(self.png)
        self.assertEqual(self.run_batch('--reference',str(ref).replace('\\','/')).returncode,0)
        self.assertEqual(self.run_batch('--reference',str(ref).replace('\\','/')).returncode,0)
        self.assertEqual((self.figure/'calls.txt').read_text().count('run'),1)
        Image.new('RGB',(20,20),'red').save(ref)
        result=self.run_batch('--reference',str(ref).replace('\\','/'))
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual((self.figure/'calls.txt').read_text().count('run'),2)
        self.assertEqual(len(list(self.figure.glob('.imagegen-previous.*'))),1)
    def test_partial_and_cli_failure_never_stamp_success(self):
        for mode in ['partial','failure']:
            self.fake(mode); result=self.run_batch()
            self.assertEqual(result.returncode,1,result.stdout+result.stderr)
            self.assertFalse((self.figure/'.imagegen-prompt.sha256').exists())
        self.fake();self.assertEqual(self.run_batch().returncode,0)
    def test_corrupted_cached_candidate_is_not_skipped(self):
        self.fake();self.assertEqual(self.run_batch().returncode,0)
        (self.figure/'candidate-2.png').write_text('broken',encoding='utf-8')
        self.assertEqual(self.run_batch().returncode,0)
        self.assertEqual((self.figure/'calls.txt').read_text().count('run'),2)
    def test_changed_prompt_keeps_previous_run_log(self):
        self.fake();self.assertEqual(self.run_batch().returncode,0)
        (self.figure/'prompt.txt').write_text('A changed prompt.',encoding='utf-8')
        self.assertEqual(self.run_batch().returncode,0)
        backup=next(self.figure.glob('.imagegen-previous.*'))
        self.assertTrue((backup/'run.log').exists())

if __name__=='__main__': unittest.main()
