#!/usr/bin/env python3
"""Top-venue paper pool built from Paper Copilot (papercopilot/paperlists).

The pool is the external reference for topic scope and taste (飞书「初步选题」: 主要三大会作为公开池).
Personal fields (emails, gender, ORCID, affiliations, author lists) are not kept.

  python tools/paper_pool.py fetch  [--venues iclr,icml,nips] [--years 2023-2026]   # raw JSON → cache
  python tools/paper_pool.py build                                                    # cache → data/pool/top3.jsonl.gz
  python tools/paper_pool.py search "keyword[|keyword]" [--venue icml] [--year 2025] [--status oral,spotlight] [-n 30]
  python tools/paper_pool.py stats  "keyword[|keyword]"                               # per venue-year counts, acceptance, tiers, mean rating
"""
import argparse, gzip, json, re, statistics, sys, urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path.home() / ".cache" / "bigauto" / "paperlists"
POOL = ROOT / "data" / "pool" / "top3.jsonl.gz"
RAW = "https://raw.githubusercontent.com/papercopilot/paperlists/main/{v}/{v}{y}.json"
LFS = "https://media.githubusercontent.com/media/papercopilot/paperlists/main/{v}/{v}{y}.json"
TIER = {"oral": 3, "spotlight": 2, "poster": 1}


def years(spec):
    a, _, b = spec.partition("-")
    return list(range(int(a), int(b or a) + 1))


def fetch(args):
    CACHE.mkdir(parents=True, exist_ok=True)
    for v in args.venues.split(","):
        for y in years(args.years):
            out = CACHE / f"{v}{y}.json"
            if out.exists() and out.stat().st_size > 1000:
                print("cached", out.name); continue
            data = b""
            for url in (RAW, LFS):  # large years are Git LFS pointers on the raw host
                try:
                    data = urllib.request.urlopen(url.format(v=v, y=y), timeout=300).read()
                except Exception as e:
                    print("  ", v, y, url.split("/")[2], type(e).__name__); data = b""; continue
                if not data.startswith(b"version https://git-lfs"):
                    break
            if data and not data.startswith(b"version https://git-lfs"):
                out.write_bytes(data); print("fetched", out.name, f"{len(data)/1e6:.1f}MB")
            else:
                print("missing", out.name, "(build falls back to the gallery pool for this venue-year)")


def tier(status):
    s = (status or "").lower()
    if "reject" in s or "withdraw" in s or "desk" in s:
        return 0
    return next((t for k, t in TIER.items() if k in s), 1)


def mean_rating(r):
    for k in ("rating_avg", "recommendation_avg"):
        v = r.get(k)
        if isinstance(v, str) and v:
            try:
                v = json.loads(v)
            except ValueError:
                continue
        if isinstance(v, list) and v:
            return round(float(v[0]), 2)
    return None


def build(args):
    POOL.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with gzip.open(POOL, "wt", encoding="utf-8") as fo:
        for f in sorted(CACHE.glob("*.json")):
            m = re.match(r"([a-z]+)(\d{4})", f.stem)
            venue, year = m.group(1), int(m.group(2))
            for r in json.loads(f.read_text(encoding="utf-8")):
                rec = {"venue": venue, "year": year, "id": r.get("id", ""), "title": r.get("title", "").strip(),
                       "status": r.get("status", ""), "tier": tier(r.get("status")), "track": r.get("track", ""),
                       "area": r.get("primary_area", ""), "keywords": r.get("keywords", ""), "tldr": r.get("tldr", ""),
                       "abstract": (r.get("abstract") or "")[:600], "rating": mean_rating(r),
                       "n_reviews": len([x for x in (r.get("reviewers") or "").split(";") if x]),
                       "url": r.get("openreview") or r.get("site", "")}
                if rec["title"]:
                    fo.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
        n += gallery_fallback(fo)
    print(f"wrote {n} records → {POOL.relative_to(ROOT)} ({POOL.stat().st_size/1e6:.1f}MB)")


GALLERY_POOL = ROOT / "third_party" / "topconf-gallery" / "data" / "pool"
GALLERY_VENUE = {"iclr": "iclr", "icml": "icml", "neurips": "nips"}


def gallery_fallback(fo):
    """Accepted-paper lists from the figure gallery for venue-years missing from the cache (title + link only)."""
    have = {f.stem for f in CACHE.glob("*.json")}
    n = 0
    for f in sorted(GALLERY_POOL.glob("*_20*.jsonl")):
        gv, _, y = f.stem.partition("_")
        v = GALLERY_VENUE.get(gv)
        if not v or not y.isdigit() or f"{v}{y}" in have:
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            status = (r.get("accept_tier") or r.get("award") or "Accept").strip() or "Accept"
            rec = {"venue": v, "year": int(y), "id": r.get("id", ""), "title": r.get("title", "").strip(), "status": status,
                   "tier": max(1, tier(status)), "track": "main", "area": "", "keywords": "", "tldr": "", "abstract": "",
                   "rating": None, "n_reviews": 0, "url": r.get("page", ""), "source": "gallery-pool"}
            if rec["title"]:
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
        print(f"  fallback {v}{y}: gallery pool (accepted titles only)")
    return n


def load():
    with gzip.open(POOL, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def match(rec, pat):
    text = " ".join([rec["title"], rec["keywords"], rec["area"], rec["tldr"], rec["abstract"]])
    return re.search(pat, text, re.I) is not None


def search(args):
    st = {s.strip().lower() for s in args.status.split(",") if s.strip()}
    hits = [r for r in load() if match(r, args.query)
            and (not args.venue or r["venue"] == args.venue) and (not args.year or r["year"] == args.year)
            and (not st or any(s in r["status"].lower() for s in st))]
    hits.sort(key=lambda r: (r["tier"], r["rating"] or 0, r["year"]), reverse=True)
    for r in hits[:args.n]:
        print(f"[{r['venue']}{r['year']} {r['status']:<9} {r['rating'] if r['rating'] is not None else '-':>4}] {r['title']}  {r['url']}")
    print(f"-- {len(hits)} matches", file=sys.stderr)


def stats(args):
    g = defaultdict(list)
    for r in load():
        if match(r, args.query):
            g[(r["venue"], r["year"])].append(r)
    print("venue year  total  accepted  oral+spot  mean_rating(accepted)  mean_rating(rejected)")
    for (v, y), rs in sorted(g.items()):
        acc = [r for r in rs if r["tier"] > 0]; rej = [r for r in rs if r["tier"] == 0]
        top = [r for r in rs if r["tier"] >= 2]
        mr = lambda xs: f"{statistics.mean([r['rating'] for r in xs if r['rating'] is not None]):.2f}" if any(r["rating"] is not None for r in xs) else "-"
        print(f"{v:5s} {y}  {len(rs):5d}  {len(acc):8d}  {len(top):9d}  {mr(acc):>21}  {mr(rej):>21}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch"); p.add_argument("--venues", default="iclr,icml,nips"); p.add_argument("--years", default="2023-2026")
    sub.add_parser("build")
    p = sub.add_parser("search"); p.add_argument("query"); p.add_argument("--venue"); p.add_argument("--year", type=int)
    p.add_argument("--status", default=""); p.add_argument("-n", type=int, default=30)
    p = sub.add_parser("stats"); p.add_argument("query")
    a = ap.parse_args()
    {"fetch": fetch, "build": build, "search": search, "stats": stats}[a.cmd](a)


if __name__ == "__main__":
    main()
