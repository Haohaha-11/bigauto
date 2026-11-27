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
        # Exercise the normal Windows launch path; the installer must require real links itself.
        env.pop('MSYS', None)
        return subprocess.run([BASH, str(ROOT / 'tools/install.sh'), *map(str, args)],
                              cwd=self.base, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)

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

    def test_conflicting_skill_does_not_report_success_or_change_root(self):
        skill = self.project / '.claude/skills/ba-topic'
        skill.mkdir(parents=True)
        sentinel = skill / 'SKILL.md'
        sentinel.write_text('Existing user-managed skill', encoding='utf-8')
        marker = self.project / '.bigauto/root'
        marker.parent.mkdir()
        marker.write_text('existing-installation', encoding='utf-8')
        before = {p.relative_to(self.project): p.read_bytes()
                  for p in self.project.rglob('*') if p.is_file()}
        profile = self.base / 'minimal.sh'
        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=()\n', encoding='utf-8')
        result = self.run_install(self.project, '--init', '--profile', profile)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('ba-topic', result.stderr)
        self.assertNotIn('Done. In', result.stdout)
        after = {p.relative_to(self.project): p.read_bytes()
                 for p in self.project.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def snapshot_project(self):
        return {str(p.relative_to(self.project)): (
            ('link', os.readlink(p)) if p.is_symlink() else
            ('file', p.read_bytes()) if p.is_file() else ('directory', None))
            for p in self.project.rglob('*')}

    def test_upstream_link_conflict_rejected_before_any_project_write(self):
        skill = self.project / '.claude/skills/session-handoff'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text('User-owned upstream skill', encoding='utf-8')
        profile = self.base / 'upstream.sh'
        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=(third_party/hero/skills/session-handoff)\n', encoding='utf-8')
        before = self.snapshot_project()
        result = self.run_install(self.project, '--profile', profile, '--init')
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('session-handoff', result.stderr)
        self.assertEqual(before, self.snapshot_project())
        self.assertFalse((self.project / '.bigauto').exists())

    def test_aris_conflict_rejected_before_bigauto_links_or_root_write(self):
        skill = self.project / '.claude/skills/research-wiki'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text('User-owned ARIS skill', encoding='utf-8')
        profile = self.base / 'minimal.sh'
        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=()\n', encoding='utf-8')
        before = self.snapshot_project()
        result = self.run_install(self.project, '--profile', profile, '--init')
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('research-wiki', result.stdout + result.stderr)
        self.assertNotIn('Done. In', result.stdout)
        self.assertEqual(before, self.snapshot_project())

    def test_foreign_skill_symlink_is_preserved(self):
        target = self.base / 'user skill'
        target.mkdir()
        (target / 'SKILL.md').write_text('Foreign skill', encoding='utf-8')
        skill = self.project / '.claude/skills/ba-topic'
        skill.parent.mkdir(parents=True)
        skill.symlink_to(target, target_is_directory=True)
        before = self.snapshot_project()
        result = self.run_install(self.project, '--init')
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('ba-topic', result.stderr)
        self.assertEqual(before, self.snapshot_project())
        self.assertEqual((target / 'SKILL.md').read_text(encoding='utf-8'), 'Foreign skill')

    def test_dry_run_reports_conflict_without_writes(self):
        skill = self.project / '.claude/skills/ba-topic'
        skill.mkdir(parents=True)
        before = self.snapshot_project()
        result = self.run_install(self.project, '--dry-run', '--init')
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('ba-topic', result.stderr)
        self.assertEqual(before, self.snapshot_project())

    def test_help_has_no_side_effects(self):
        result = self.run_install('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_unmatched_link_dir_rejected_before_mkdir(self):
        profile = self.base / 'bad-link.sh'
        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=(third_party/does-not-exist/foo)\n', encoding='utf-8')
        result = self.run_install(self.project, '--profile', profile, '--init')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('LINK_DIRS', result.stderr)
        self.assertFalse(self.project.exists())

    def test_init_and_repeat_preserve_project_work(self):
        first = self.run_install(self.project, '--init')
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        state = self.project / 'bigauto.yaml'
        self.assertTrue(state.is_file())
        root_pointer = (self.project / '.bigauto/root').read_text(encoding='utf-8').strip()
        self.assertEqual(Path(root_pointer).resolve(), ROOT.resolve(), f'.bigauto/root unusable in native Python: {root_pointer!r}')
        self.assertTrue((self.project / 'Experiment/pilot').is_dir())
        self.assertTrue((self.project / 'Experiment/main').is_dir())
        self.assertFalse((self.project / 'Experiment/pilot/PILOT.md').exists())
        self.assertFalse((self.project / 'Experiment/main/EXP_CARD.md').exists())
        self.assertTrue((self.project / '.claude/skills/bigauto/SKILL.md').is_file())
        self.assertTrue((self.project / '.claude/skills/bigauto').is_symlink())
        self.assertTrue((self.project / '.claude/skills/research-wiki').is_symlink())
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
