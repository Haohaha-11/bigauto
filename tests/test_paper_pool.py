import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools import paper_pool


class PaperPoolBuildTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.cache = self.root / "cache"
        self.gallery = self.root / "gallery"
        self.output = self.root / "papers.jsonl.gz"
        self.cache.mkdir()
        self.gallery.mkdir()
        override = patch.object(paper_pool, "GALLERY_POOL", self.gallery)
        override.start()
        self.addCleanup(override.stop)

    def build(self):
        paper_pool.build(SimpleNamespace(cache=self.cache, output=self.output))

    def test_multi_year_gallery_uses_cache_for_only_the_available_year(self):
        rows = [
            {"title": "Gallery version of 2023", "year": 2023},
            {"title": "Gallery only in 2024", "year": 2024},
            {"title": "Gallery only in 2025", "year": 2025},
        ]
        (self.gallery / "acl_2023_2025.jsonl").write_text(
            "\n".join(map(json.dumps, rows)), encoding="utf-8"
        )
        cached = [
            {"title": "Cached version of 2023", "status": "Oral"},
            {"title": "Unaccepted", "status": "Reject", "award": "None"},
        ]
        (self.cache / "acl2023.json").write_text(json.dumps(cached), encoding="utf-8")
        self.build()
        result = {row["title"]: row for row in paper_pool.load(self.output)}
        self.assertNotIn("Gallery version of 2023", result)
        self.assertEqual(result["Cached version of 2023"]["source"], "paperlists")
        self.assertEqual(result["Unaccepted"]["tier"], 0)
        self.assertEqual(result["Gallery only in 2024"]["year"], 2024)
        self.assertEqual(result["Gallery only in 2025"]["source"], "gallery-pool")
        first_bytes = self.output.read_bytes()
        self.build()
        self.assertEqual(self.output.read_bytes(), first_bytes)

    def test_malformed_cache_does_not_replace_existing_snapshot(self):
        (self.cache / "acl2024.json").write_text("{truncated", encoding="utf-8")
        self.output.write_bytes(b"previous snapshot")
        with self.assertRaisesRegex(SystemExit, "invalid Paper Copilot cache: acl2024.json"):
            self.build()
        self.assertEqual(self.output.read_bytes(), b"previous snapshot")
        self.assertEqual(list(self.root.glob(f".{self.output.name}.*")), [])

    def test_fetch_replaces_invalid_cache_then_reuses_valid_small_cache(self):
        path = self.cache / "acl2024.json"
        path.write_bytes(b"<html>" + b" " * 1500)
        data = b'[{"title": "Short valid cache"}]'
        args = SimpleNamespace(cache=self.cache, venues="acl", years="2024")
        with patch.object(paper_pool, "download_with_gh", return_value=data) as download:
            paper_pool.fetch(args)
            paper_pool.fetch(args)
        download.assert_called_once_with("acl", 2024)
        self.assertEqual(path.read_bytes(), data)
