import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.prose_compare import clean, profile, sentences


class ProseCompareTests(unittest.TestCase):
    def test_profile_counts_prose_only(self):
        p = profile("# Title 2025\nWe present FooNet (ours), a 5B model. It runs at 30 FPS, e.g. on one GPU. See https://x.org/12.")
        self.assertEqual(p["numbers"], 2)  # 5B and 30, not the title year or the URL
        self.assertEqual(p["parens"], 1)

    def test_latex_is_stripped(self):
        self.assertEqual(clean(r"\textbf{Fast} models \cite{a2024} win. % note 12"), "Fast models win.")

    def test_abbreviations_do_not_split_sentences(self):
        self.assertEqual(len(sentences("Prior work, e.g. Foo et al. Bar, fails. We fix it.")), 2)

    def test_compare_reports_median_and_ours(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "a.txt").write_text("# Paper A\n\nWorlds change. We track them.\n", encoding="utf-8")
            (d / "ours.txt").write_text("We present X (a model) with 3 parts.\n", encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "tools/prose_compare.py"), "compare", str(d), "--ours", str(d / "ours.txt")],
                               capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("median of 1", r.stdout)
        self.assertIn("Paper A: Worlds change.", r.stdout)


if __name__ == "__main__":
    unittest.main()
