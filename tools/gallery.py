#!/usr/bin/env python3
"""Figure-1 style references from the top-conference gallery (third_party/topconf-gallery).

Used by ba-figure step 1: pick a few reference figures of the right pattern before generating.

  python tools/gallery.py search "agent|retrieval" [--pattern pipeline] [--venue iclr] [--min-year 2024] [-n 12]
  python tools/gallery.py fetch <id> [<id> ...] [--out DIR]     # download images (not committed; cached)
  python tools/gallery.py patterns                               # counts per visual pattern

Queries use literal keyword alternatives separated by |. Add --regex for regular expressions.

Patterns: teaser, architecture, conceptual, pipeline, framework, taxonomy.
"""
import argparse, hashlib, json, sys, urllib.request
from collections import Counter
from pathlib import Path

if __package__:
    from .paper_pool import compile_query
else:
    from paper_pool import compile_query

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "third_party" / "topconf-gallery" / "data" / "figures.json"
SELECTED = ROOT / "third_party" / "topconf-gallery" / "data" / "selected.json"
RAW = "https://raw.githubusercontent.com/qwdwqfwq/topconf-paper-figure-gallery/main/{path}"
CACHE = Path.home() / ".cache" / "bigauto" / "gallery"


def figures():
    return json.loads(FIGS.read_text(encoding="utf-8"))


def search(a):
    pat = compile_query(a.query, getattr(a, "regex", False))
    hits = [f for f in figures() if pat.search(f["title"])
            and (not a.pattern or f["pattern"] == a.pattern)
            and (not a.venue or f["venue"] == a.venue) and f["year"] >= a.min_year]
    hits.sort(key=lambda f: (f.get("score") or 0), reverse=True)
    for f in hits[:a.n]:
        print(f"{f['id']:22s} {f['pattern']:12s} {f['venue']}{f['year']}  score {f.get('score', '-'):>6}  {f['title'][:90]}")
    print(f"-- {len(hits)} matches", file=sys.stderr)


def fetch(a):
    by_id = {f["id"]: f for f in figures()}
    out = Path(a.out) if a.out else CACHE
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    for i in a.ids:
        f = by_id.get(i)
        if not f:
            print("unknown id", i, file=sys.stderr)
            failed = True
            continue
        # Distinct source directories can use the same filename. Cache by source.
        source_key = hashlib.sha256(f["image"].encode("utf-8")).hexdigest()[:12]
        dst = out / (source_key + "-" + Path(f["image"]).name)
        if not dst.exists():
            dst.write_bytes(urllib.request.urlopen(RAW.format(path=f["image"]), timeout=120).read())
        print(dst)
    return int(failed)


def patterns(_):
    for k, v in Counter(f["pattern"] for f in figures()).most_common():
        print(f"{k:14s} {v}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("search"); p.add_argument("query", help="literal keywords separated by |; use --regex for a regular expression"); p.add_argument("--regex", action="store_true"); p.add_argument("--pattern"); p.add_argument("--venue")
    p.add_argument("--min-year", type=int, default=2023); p.add_argument("-n", type=int, default=12)
    p = sub.add_parser("fetch"); p.add_argument("ids", nargs="+"); p.add_argument("--out")
    sub.add_parser("patterns")
    a = ap.parse_args()
    return {"search": search, "fetch": fetch, "patterns": patterns}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
