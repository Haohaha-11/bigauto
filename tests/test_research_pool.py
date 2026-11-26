import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from tools import paper_pool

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

if __name__=='__main__': unittest.main()
