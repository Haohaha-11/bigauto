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
# On Windows plain `bash` may be WSL, so use Git Bash there.
BASH=Path('C:/Program Files/Git/bin/bash.exe') if os.name=='nt' else Path(shutil.which('bash') or '/bin/bash')

def bash_path(path):
    value=str(path).replace('\\','/')
    return '/' + value[0].lower() + value[2:] if len(value)>1 and value[1]==':' else value

@unittest.skipUnless(BASH.exists(), 'Bash required for batch shell tests')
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
        self.mock.chmod(0o755)
    def run_batch(self,*args):
        env=os.environ.copy();env['CODEX_BIN']=env['AGY_BIN']=bash_path(self.mock);env.pop('IMAGEGEN_BACKEND',None);env['PYTHON_BIN']=sys.executable.replace('\\','/')
        return subprocess.run([str(BASH),str(ROOT/'tools/imagegen_batch.sh').replace('\\','/'),*map(str,args),str(self.figure).replace('\\','/')],env=env,capture_output=True,text=True,encoding='utf-8')
    def test_text_named_png_must_fail(self):
        self.fake('text'); result=self.run_batch()
        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
        self.assertFalse((self.figure/'.imagegen-prompt.sha256').exists())
        self.assertFalse((self.figure/'.imagegen-active').exists())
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
    def test_gemini_backend_gets_reference_copy_and_scoped_permissions(self):
        self.fake();ref=self.root/'style ref.png';ref.write_bytes(self.png)
        self.mock.write_text(self.mock.read_text(encoding='utf-8')+'printf "%s\\n" "$@" > args.txt\n',encoding='utf-8')
        args=('--backend','gemini','--reference',str(ref).replace('\\','/'))
        result=self.run_batch(*args)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        sent=(self.figure/'args.txt').read_text(encoding='utf-8')
        self.assertIn('.imagegen-refs/1-style ref.png',sent)
        self.assertIn('command(cp)',sent)
        self.assertNotIn('dangerously',sent)
        self.assertEqual((self.figure/'.imagegen-refs/1-style ref.png').read_bytes(),self.png)
        self.assertEqual(self.run_batch(*args).returncode,0)
        self.assertEqual((self.figure/'calls.txt').read_text().count('run'),1)
        self.assertEqual(self.run_batch('--reference',str(ref).replace('\\','/')).returncode,0)
        self.assertEqual((self.figure/'calls.txt').read_text().count('run'),2)
    def test_unknown_backend_is_rejected(self):
        self.fake();result=self.run_batch('--backend','nope')
        self.assertEqual(result.returncode,2,result.stdout+result.stderr)
        self.assertFalse((self.figure/'calls.txt').exists())
    def test_partial_and_cli_failure_never_stamp_success(self):
        for mode in ['partial','failure']:
            self.fake(mode); result=self.run_batch()
            self.assertEqual(result.returncode,1,result.stdout+result.stderr)
            self.assertFalse((self.figure/'.imagegen-prompt.sha256').exists())
            self.assertFalse((self.figure/'.imagegen-active').exists())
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

    def test_lock_records_owner_and_success_cleans_lock(self):
        self.fake()
        self.mock.write_text(self.mock.read_text(encoding='utf-8').replace(
            'printf "run\\n" >> calls.txt',
            'cp .imagegen-active/owner.txt owner-observed.txt\nprintf "run\\n" >> calls.txt'), encoding='utf-8')
        result=self.run_batch()
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        observed=(self.figure/'owner-observed.txt').read_text(encoding='utf-8')
        self.assertRegex(observed,r'pid=[0-9]+')
        self.assertIn('host=',observed)
        self.assertIn('started_utc=',observed)
        self.assertFalse((self.figure/'.imagegen-active').exists())
    def test_legacy_lock_reports_manual_recovery_and_stays_intact(self):
        self.fake();lock=self.figure/'.imagegen-active';lock.mkdir()
        result=self.run_batch()
        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
        self.assertIn('owner metadata unavailable',result.stderr)
        self.assertIn('child processes',result.stderr)
        self.assertIn('rmdir --',result.stderr)
        self.assertTrue(lock.is_dir())
        self.assertFalse((self.figure/'calls.txt').exists())
    def test_unknown_owner_is_not_automatically_reclaimed(self):
        self.fake();lock=self.figure/'.imagegen-active';lock.mkdir()
        metadata='pid=999999999\nhost=another-host\nstarted_utc=2000-01-01T00:00:00Z\n'
        (lock/'owner.txt').write_text(metadata,encoding='utf-8')
        result=self.run_batch()
        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
        self.assertIn('pid=999999999',result.stderr)
        self.assertIn('another-host',result.stderr)
        self.assertEqual((lock/'owner.txt').read_text(encoding='utf-8'),metadata)
        self.assertFalse((self.figure/'calls.txt').exists())
    def test_manual_recovery_commands_handle_spaces_and_allow_retry(self):
        self.fake()
        renamed=self.root/"figure ' space";self.figure.rename(renamed);self.figure=renamed
        lock=self.figure/'.imagegen-active';lock.mkdir()
        (lock/'owner.txt').write_text('pid=999999999\nhost=test-fixture\n',encoding='utf-8')
        result=self.run_batch()
        commands=[line.strip() for line in result.stderr.splitlines()
                  if line.startswith('  rm -f -- ') or line.startswith('  rmdir -- ')]
        self.assertEqual(len(commands),2,result.stderr)
        # The fixture has no owner process. Execute only the emitted recovery commands.
        cleanup=subprocess.run([str(BASH),'-c','\n'.join(commands)],capture_output=True,text=True)
        self.assertEqual(cleanup.returncode,0,cleanup.stderr)
        self.assertFalse(lock.exists())
        retry=self.run_batch()
        self.assertEqual(retry.returncode,0,retry.stdout+retry.stderr)
        self.assertFalse(lock.exists())

    def test_relative_python_and_windows_backslash_codex_bin_work_after_cd(self):
        self.fake()
        py_wrap = self.root / 'pywrap.sh'
        py_wrap.write_text(f'#!/usr/bin/env bash\nexec "{sys.executable.replace(chr(92), "/")}" "$@"\n', encoding='utf-8')
        py_wrap.chmod(0o755)
        env = os.environ.copy()
        env['CODEX_BIN'] = r'.\mock.sh'
        env['PYTHON_BIN'] = './pywrap.sh'
        result = subprocess.run(
            [str(BASH), str(ROOT / 'tools/imagegen_batch.sh').replace('\\', '/'), str(self.figure).replace('\\', '/')],
            cwd=self.root, env=env, capture_output=True, text=True, encoding='utf-8',
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.figure / '.imagegen-prompt.sha256').is_file())

if __name__=='__main__': unittest.main()
