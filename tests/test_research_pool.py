import contextlib
import io
import gzip
import json
import subprocess
import sys
import statistics
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from tools import paper_pool, gallery

class ResearchPoolRegressionTests(unittest.TestCase):
    def test_rating_variants_and_missing_values(self):
        for raw in (4.5, "4.5", [4.5], "[4.5]"):
            with self.subTest(raw=raw):
                self.assertEqual(paper_pool.mean_rating({"rating_avg": raw}), 4.5)
        for raw in (["N/A"], [None], [True], ["NaN"], ["Infinity"], {}, True):
            with self.subTest(raw=raw):
                self.assertEqual(paper_pool.mean_rating({"rating_avg": raw, "recommendation_avg": [3.5]}), 3.5)
        self.assertIsNone(paper_pool.mean_rating({"rating_avg": ["NaN"]}))

    def test_years_validate_before_fetching(self):
        self.assertEqual(paper_pool.years("2024-2026"), [2024,2025,2026])
        self.assertEqual(paper_pool.years("2025"), [2025])
        for value in ("2026-2023", "oops", "2024-", "2024-2025-2026"):
            with self.subTest(value=value), self.assertRaises(SystemExit):
                paper_pool.years(value)

    def test_cache_build_search_keeps_papers_with_missing_scores(self):
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch); cache=root/'cache'; cache.mkdir(); gallery=root/'gallery'; gallery.mkdir()
            rows=[{"title":"Evidence retrieval scalar", "rating_avg":4.5,"status":"Oral"},
                  {"title":"Evidence retrieval unavailable", "rating_avg":["N/A"],"status":"Poster"},
                  {"title":"Evidence retrieval fallback", "rating_avg":[None], "recommendation_avg":[3.5],"status":"Poster"},
                  {"title":"Evidence retrieval scalar", "rating_avg":4.5,"status":"Oral"}]
            (cache/'acl2025.json').write_text(json.dumps(rows),encoding='utf-8')
            pool=root/'pool.jsonl.gz'
            with patch.object(paper_pool,'GALLERY_POOL',gallery):
                paper_pool.build(SimpleNamespace(cache=cache,output=pool))
            records=list(paper_pool.load(pool))
            self.assertEqual(len(records),3)
            self.assertEqual([r['rating'] for r in records],[4.5,None,3.5])
            stream=io.StringIO()
            with contextlib.redirect_stdout(stream):
                paper_pool.search(SimpleNamespace(pool=pool,query='Evidence',venue='acl',year=2025,status='',source='',n=10))
            found=stream.getvalue()
            self.assertIn('retrieval unavailable',found)
            self.assertLess(found.index('retrieval scalar'),found.index('retrieval fallback'))
            self.assertLess(found.index('retrieval fallback'),found.index('retrieval unavailable'))

class ResearchStatusRegressionTests(unittest.TestCase):
    def test_decisions_distinguish_unknown_rejection_and_withdrawal(self):
        cases = {
            "": ("unknown", None), "Submitted": ("unknown", None),
            "Under Review": ("unknown", None), "Not Oral": ("unknown", None),
            "Not Spotlight": ("unknown", None), "oral-nominated": ("unknown", None),
            "Temporal": ("unknown", None), "Reject (oral-nominated)": ("rejected", 0),
            "Desk Rejected": ("rejected", 0), "Withdrawn (Oral)": ("withdrawn", 0),
            "Not Accepted": ("rejected", 0), "unaccepted": ("unknown", None),
            "Not accepted (Oral)": ("rejected", 0), "Accepted": ("accepted", 1),
            "Accept (Oral)": ("accepted", 3), "Accept (Spotlight)": ("accepted", 2),
            "Poster (not oral)": ("accepted", 1),
            "finding": ("accepted", 1), "Highlight": ("accepted", 2),
            "Not Highlight": ("unknown", None),
        }
        for status, (decision, tier) in cases.items():
            with self.subTest(status=status):
                self.assertEqual(paper_pool.status_info(status)[0], decision)
                self.assertEqual(paper_pool.tier(status), tier)

    def make_legacy_pool(self, root):
        statuses = ["Submitted", "Under Review", "", "Oral", "Not Oral",
                    "Reject (oral-nominated)", "Withdrawn", "Poster", "Accept (Spotlight)"]
        path = root / "legacy.jsonl.gz"
        with gzip.open(path, "wt", encoding="utf-8") as stream:
            for index, status in enumerate(statuses):
                # Deliberately wrong old tiers must not control filtering/statistics.
                row = dict(venue="iclr", year=2025, title=f"Fixture-{index}",
                           status=status, tier=3, rating=index + 1, url="", source="paperlists")
                stream.write(json.dumps(row) + "\n")
        return path

    def test_legacy_pool_filters_and_sorts_by_current_decisions(self):
        with tempfile.TemporaryDirectory() as scratch:
            pool = self.make_legacy_pool(Path(scratch))
            for selector, wanted in [("oral", [3]), ("spotlight", [8]),
                                     ("accepted", [3, 7, 8]), ("rejected", [5]),
                                     ("withdrawn", [6]), ("unknown", [0, 1, 2, 4])]:
                with self.subTest(selector=selector):
                    stream = io.StringIO()
                    with contextlib.redirect_stdout(stream):
                        paper_pool.search(SimpleNamespace(pool=pool, query="Fixture", venue="", year=None,
                                                          status=selector, source="", n=30))
                    self.assertEqual({i for i in range(9) if f"Fixture-{i} " in stream.getvalue()}, set(wanted))
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                paper_pool.search(SimpleNamespace(pool=pool, query="Fixture", venue="", year=None,
                                                  status="", source="", n=30))
            result = stream.getvalue()
            self.assertLess(result.index("Fixture-3"), result.index("Fixture-8"))
            self.assertLess(result.index("Fixture-8"), result.index("Fixture-7"))
            self.assertLess(result.index("Fixture-7"), result.index("Fixture-4"))

    def test_legacy_pool_stats_keep_unknown_and_withdrawn_out_of_decision_means(self):
        with tempfile.TemporaryDirectory() as scratch:
            pool = self.make_legacy_pool(Path(scratch))
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                paper_pool.stats(SimpleNamespace(pool=pool, query="Fixture"))
            fields = stream.getvalue().splitlines()[1].split()
            # total, accepted, oral+spot, rejected, withdrawn, unknown
            self.assertEqual(list(map(int, fields[2:8])), [9, 3, 2, 1, 1, 4])
            self.assertEqual(fields[8:], ["7.00", "6.00"])

    def test_build_cannot_promote_unknown_rejected_or_withdrawn_via_award(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch); cache = root / "cache"; cache.mkdir()
            gallery = root / "gallery"; gallery.mkdir()
            rows = [dict(title=status or "Empty status", status=status, award="Best Paper")
                    for status in ["Submitted", "Reject", "Withdrawn", "Poster", ""]]
            (cache / "iclr2025.json").write_text(json.dumps(rows), encoding="utf-8")
            path = root / "built.jsonl.gz"
            with patch.object(paper_pool, "GALLERY_POOL", gallery):
                paper_pool.build(SimpleNamespace(cache=cache, output=path))
            # Inspect serialized values as well as load-time migration.
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                raw = [json.loads(line) for line in stream]
            self.assertEqual([r["tier"] for r in raw], [None, 0, 0, 3, None])
            self.assertEqual([r["tier"] for r in paper_pool.load(path)], [None, 0, 0, 3, None])

class ResearchQueryRegressionTests(unittest.TestCase):
    def test_literals_alternatives_and_explicit_regex(self):
        self.assertTrue(paper_pool.match({"title": "C++ retrieval"}, "C++"))
        self.assertFalse(paper_pool.match({"title": "C language"}, "C++"))
        self.assertTrue(paper_pool.match({"title": "a(b"}, "a(b"))
        self.assertTrue(paper_pool.match({"title": "retrieval"}, "agent|retrieval"))
        self.assertTrue(paper_pool.match({"title": "query?"}, "query?"))
        self.assertFalse(paper_pool.match({"title": "query"}, "query?"))
        self.assertTrue(paper_pool.compile_query("a.*b", regex=True).search("a to b"))
        with self.assertRaisesRegex(SystemExit, "Invalid --regex"):
            paper_pool.compile_query("a(b", regex=True)

    def test_gallery_uses_literal_queries_and_keeps_alternatives(self):
        rows = [dict(id=str(i), title=title, pattern="pipeline", venue="iclr", year=2025)
                for i, title in enumerate(["C language", "C++", "a(b", "retrieval"])]
        for query, expected in [("C++", ["1"]), ("a(b", ["2"]), ("C++|retrieval", ["1", "3"])]:
            with self.subTest(query=query), patch.object(gallery, "figures", return_value=rows):
                stream = io.StringIO()
                with contextlib.redirect_stdout(stream):
                    gallery.search(SimpleNamespace(query=query, pattern=None, venue=None, min_year=2024, n=10))
                self.assertEqual([line.split()[0] for line in stream.getvalue().splitlines()], expected)

    def test_missing_pool_cli_gives_recovery_without_traceback(self):
        with tempfile.TemporaryDirectory() as scratch:
            missing = Path(scratch) / "not built.gz"
            for command in ["search", "stats"]:
                result = subprocess.run([sys.executable, "-X", "utf8", str(paper_pool.ROOT / "tools/paper_pool.py"),
                                         command, "a(b", "--pool", str(missing)], capture_output=True, text=True,
                                        encoding="utf-8", timeout=20)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("fetch", result.stderr)
                self.assertIn("build", result.stderr)
                self.assertIn(str(missing), result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(missing.exists())

    def test_upstream_mean_std_pair_is_not_averaged(self):
        # Official paperlists/iclr/iclr2024.json, id 0074qaufB6.
        scores = [1, 3, 5]
        summary = [3.0, 1.632993161855452]
        self.assertEqual(summary[0], statistics.mean(scores))
        self.assertAlmostEqual(summary[1], statistics.pstdev(scores))
        self.assertEqual(paper_pool.mean_rating({"rating_avg": summary}), 3.0)
        self.assertIsNone(paper_pool.mean_rating({"rating_avg": ["N/A", 5]}))

if __name__=='__main__': unittest.main()
