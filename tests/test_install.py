import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which('bash') if os.name != 'nt' else r'C:\Program Files\Git\bin\bash.exe'

@unittest.skipUnless(BASH and Path(BASH).exists(), 'Git Bash / bash required')
class InstallContractTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT.parent / 'reports' / 'install-scratch'
        scratch.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='case-', dir=scratch)
        self.base = Path(self.tmp.name)
        self.project = self.base / 'project with spaces'

    def tearDown(self):
        self.tmp.cleanup()

    def run_install(self, *args):
        env = os.environ.copy()
        env['MSYS'] = 'winsymlinks:nativestrict'
        return subprocess.run([BASH, str(ROOT / 'tools/install.sh'), *map(str, args)],
                              cwd=self.base, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)

    def assert_rejected_without_project(self, *args):
        result = self.run_install(*args)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertFalse(self.project.exists(), result.stdout + result.stderr)

    def test_unknown_option_rejected_without_writes(self):
        self.assert_rejected_without_project(self.project, '--inti')
        self.assertFalse((self.base / '--inti').exists())

    def test_two_project_paths_rejected_without_writes(self):
        other = self.base / 'other'
        self.assert_rejected_without_project(self.project, other)
        self.assertFalse(other.exists())

    def test_missing_profile_argument_explains_error(self):
        result = self.run_install(self.project, '--profile')
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('--profile', result.stderr)
        self.assertNotIn('unbound variable', result.stderr)
        self.assertFalse(self.project.exists())

    def test_missing_profile_rejected_before_mkdir(self):
        self.assert_rejected_without_project(self.project, '--profile', self.base / 'missing.sh')

    def test_incomplete_profile_rejected_before_mkdir(self):
        profile = self.base / 'incomplete.sh'
        profile.write_text('ARIS_SKILLS=(idea-creator)\n', encoding='utf-8')
        self.assert_rejected_without_project(self.project, '--profile', profile)

    def test_help_has_no_side_effects(self):
        result = self.run_install('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_init_and_repeat_preserve_project_work(self):
        first = self.run_install(self.project, '--init')
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        state = self.project / 'bigauto.yaml'
        self.assertTrue(state.is_file())
        self.assertTrue((self.project / '.claude/skills/bigauto/SKILL.md').is_file())
        self.assertTrue((self.project / '.aris/installed-skills.txt').is_file())
        state.write_text('project: 已有人类决定\nstage: pilot\n', encoding='utf-8')
        protected = self.project / 'Research/topic-board.md'
        protected.write_text('保留已选 T01 和评审证据\n', encoding='utf-8')
        before = {p: p.read_bytes() for p in (state, protected)}
        second = self.run_install(self.project, '--init')
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_dry_run_new_target_has_no_side_effects(self):
        result = self.run_install(self.project, '--dry-run', '--init')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(self.project.exists())

if __name__ == '__main__':
    unittest.main()
