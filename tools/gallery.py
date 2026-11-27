#!/usr/bin/env python3
"""Figure-1 style references from the top-conference gallery (third_party/topconf-gallery).

Used by ba-figure step 1: pick a few reference figures of the right pattern before generating.

  python tools/gallery.py search "agent|retrieval" [--pattern pipeline] [--venue iclr] [--min-year 2024] [-n 12]
  python tools/gallery.py fetch <id> [<id> ...] [--out DIR]     # download images (not committed; cached)
  python tools/gallery.py patterns                               # counts per visual pattern

Queries use literal keyword alternatives separated by |. Add --regex for regular expressions.

Patterns: teaser, architecture, conceptual, pipeline, framework, taxonomy, comparison, results.
"""
import argparse, hashlib, json, sys, urllib.error, urllib.request
from collections import Counter
from pathlib import Path

if __package__:
    from .paper_pool import compile_query
else:
    from paper_pool import compile_query

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "third_party" / "topconf-gallery" / "data" / "figures.json"
RAW = "https://raw.githubusercontent.com/qwdwqfwq/topconf-paper-figure-gallery/main/{path}"
CACHE = Path.home() / ".cache" / "bigauto" / "gallery"
VENUE_ALIASES = {"nips": "neurips"}


def figures():
    return json.loads(FIGS.read_text(encoding="utf-8"))


def search(a):
    pat = compile_query(a.query, getattr(a, "regex", False))
    want_pattern = a.pattern.strip().lower() if a.pattern else None
    want_venue = VENUE_ALIASES.get(a.venue.strip().lower(), a.venue.strip().lower()) if a.venue else None
    hits = [f for f in figures() if pat.search(f["title"])
            and (not want_pattern or f["pattern"].lower() == want_pattern)
            and (not want_venue or f["venue"].lower() == want_venue) and f["year"] >= a.min_year]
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
            try:
                with urllib.request.urlopen(RAW.format(path=f["image"]), timeout=120) as resp:
                    dst.write_bytes(resp.read())
            except (urllib.error.URLError, OSError) as exc:
                print(f"fetch failed for {i}: {exc}", file=sys.stderr)
                failed = True
                continue
        print(dst)
    return int(failed)


def patterns(_):
    for k, v in Counter(f["pattern"] for f in figures()).most_common():
        print(f"{k:14s} {v}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("search"); p.add_argument("query", help="literal keywords separated by |; use --regex for a regular expression"); p.add_argument("--regex", action="store_true"); p.add_argument("--pattern"); p.add_argument("--venue")
    p.add_argument("--min-year", type=int, default=2023); p.add_argument("-n", type=int, default=12)
    p = sub.add_parser("fetch"); p.add_argument("ids", nargs="+"); p.add_argument("--out")
    sub.add_parser("patterns")
    a = ap.parse_args()
    if a.cmd == "search" and a.n < 0:
        ap.error("-n must be nonnegative")
    return {"search": search, "fetch": fetch, "patterns": patterns}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
