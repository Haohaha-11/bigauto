#!/usr/bin/env python3
"""Searchable major-conference paper pool built from Paper Copilot.

The pool is the structured venue reference for BigAuto topic scoping. Current papers
from papers.cool and arXiv remain discovery and primary-preprint sources and are
recorded through the ba-topic and ba-survey workflows.

  python tools/paper_pool.py venues
  python tools/paper_pool.py sources
  python tools/paper_pool.py fetch [--venues core|all-major|aaai,acl,...] [--years 2023-2026] [--cache DIR]
  python tools/paper_pool.py build [--cache DIR] [--output FILE]
  python tools/paper_pool.py search "keyword[|keyword]" [--venue icml,cvpr] [--year 2025]
      [--status oral,spotlight] [--source paperlists] [--pool FILE] [-n 30]
  python tools/paper_pool.py stats "keyword[|keyword]" [--pool FILE]

Personal fields such as emails, gender, ORCID, affiliations, and author lists are not
kept in the normalized pool.
"""
import argparse, gzip, io, json, math, re, shutil, statistics, subprocess, sys, urllib.request
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path.home() / ".cache" / "bigauto" / "paperlists"
POOL = ROOT / "data" / "pool" / "top3.jsonl.gz"
RAW = "https://raw.githubusercontent.com/papercopilot/paperlists/main/{v}/{v}{y}.json"
LFS = "https://media.githubusercontent.com/media/papercopilot/paperlists/main/{v}/{v}{y}.json"

# The core set is the default for topic scoping. The larger set exposes the major
# venues available in Paper Copilot without forcing every project to download all of
# them. Venue names follow the upstream directory names, so NeurIPS is ``nips``.
CORE_VENUES = (
    "aaai", "acl", "cvpr", "eccv", "emnlp", "iccv", "iclr", "icml", "nips", "naacl"
)
ALL_MAJOR_VENUES = (
    "aaai", "acl", "acmmm", "aistats", "colm", "colt", "corl", "cvpr", "eccv",
    "emnlp", "iccv", "iclr", "icml", "icra", "ijcai", "iros", "kdd", "naacl",
    "nips", "rss", "siggraph", "uai", "wacv", "www"
)
VENUE_LABELS = {
    "aaai": "AAAI", "acl": "ACL", "acmmm": "ACM MM", "aistats": "AISTATS",
    "colm": "COLM", "colt": "COLT", "corl": "CoRL", "cvpr": "CVPR",
    "eccv": "ECCV", "emnlp": "EMNLP", "iccv": "ICCV", "iclr": "ICLR",
    "icml": "ICML", "icra": "ICRA", "ijcai": "IJCAI", "iros": "IROS",
    "kdd": "KDD", "naacl": "NAACL", "nips": "NeurIPS", "rss": "RSS",
    "siggraph": "SIGGRAPH", "uai": "UAI", "wacv": "WACV", "www": "The Web Conference",
}
SOURCES = {
    "paperlists": "structured conference records, venue status, and available review signals",
    "papers.cool": "current-paper discovery through arXiv category and time views",
    "arxiv": "primary-preprint verification, IDs, abstracts, and PDFs via aris:arxiv",
}
TIER = {"oral": 3, "outstanding": 3, "best": 3, "spotlight": 2, "poster": 1,
        "technical": 1, "findings": 1, "long": 1, "short": 1, "accept": 1}


def years(spec):
    match = re.fullmatch(r"(\d{4})(?:-(\d{4}))?", spec.strip())
    if not match:
        raise SystemExit("years must be YYYY or YYYY-YYYY")
    first, last = int(match[1]), int(match[2] or match[1])
    if first > last:
        raise SystemExit("year range must start before it ends")
    return list(range(first, last + 1))


def venues(spec):
    """Expand a venue selector and reject names unsupported by the upstream pool."""
    value = (spec or "core").strip().lower()
    if value in {"core", "default"}:
        return list(CORE_VENUES)
    if value in {"all", "all-major", "major"}:
        return list(ALL_MAJOR_VENUES)
    selected = [v.strip().lower() for v in value.split(",") if v.strip()]
    unknown = sorted(set(selected) - set(ALL_MAJOR_VENUES))
    if unknown:
        raise SystemExit(f"unsupported venue(s): {', '.join(unknown)}; run `venues` to list supported names")
    return selected


def venue_filter(value):
    return {v.strip().lower() for v in value.split(",") if v.strip()} if value else set()


def text_value(value):
    if isinstance(value, list):
        return " ".join(str(item) for item in value)
    return str(value or "")


@contextmanager
def replace_after_write(path):
    # Keep a failed write from truncating a usable cache or published snapshot.
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        yield temporary
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def paperlists_records(data):
    records = json.loads(data)
    if not isinstance(records, list) or any(not isinstance(record, dict) for record in records):
        raise ValueError("expected a JSON list of paper records")
    return records


def usable_paperlists(data):
    if not data:
        return False
    try:
        return any(text_value(row.get("title")).strip() for row in paperlists_records(data))
    except ValueError:
        return False


def download_with_gh(venue, year):
    """Use an authenticated GitHub CLI when available, then fall back to raw HTTP."""
    if not shutil.which("gh"):
        return None
    endpoint = f"repos/papercopilot/paperlists/contents/{venue}/{venue}{year}.json"
    try:
        result = subprocess.run(
            ["gh", "api", "-H", "Accept: application/vnd.github.raw", endpoint],
            capture_output=True,
            timeout=300,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


def fetch(args):
    args.cache.mkdir(parents=True, exist_ok=True)
    for v in venues(args.venues):
        for y in years(args.years):
            out = args.cache / f"{v}{y}.json"
            if out.exists() and usable_paperlists(out.read_bytes()):
                print("cached", out.name)
                continue
            data = download_with_gh(v, y)
            source = "gh"
            if not usable_paperlists(data):
                data = None
                for url in (RAW, LFS):  # The raw host may return a Git LFS pointer.
                    source = url.split("/")[2]
                    try:
                        with urllib.request.urlopen(url.format(v=v, y=y), timeout=300) as resp:
                            candidate = resp.read()
                    except OSError as e:
                        print("  ", v, y, source, type(e).__name__)
                        continue
                    if usable_paperlists(candidate):
                        data = candidate
                        break
            if data is None:
                print("missing", out.name, "(gallery fallback if available)")
                continue
            with replace_after_write(out) as temporary:
                temporary.write_bytes(data)
            print("fetched", out.name, f"{len(data)/1e6:.1f}MB", f"via {source}")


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
        # Upstream averages may be scalars or metric lists; preserve the first
        # metric convention instead of averaging unrelated review dimensions.
        if isinstance(v, list):
            v = v[0] if v else None
        if isinstance(v, bool):
            continue
        try:
            value = float(v)
        except (TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(value):
            return round(value, 2)
    return None


def record_key(record):
    """Use venue, year, and normalized title to deduplicate source fallbacks."""
    title = re.sub(r"\W+", " ", text_value(record.get("title", "")).lower()).strip()
    if title:
        return record.get("venue"), record.get("year"), title
    return record.get("venue"), record.get("year"), text_value(record.get("id", "")).lower()


def build(args):
    output = args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    with replace_after_write(output) as temporary:
        # Exclude the temporary filename and build time from the gzip header.
        with temporary.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as packed:
            with io.TextIOWrapper(packed, encoding="utf-8", newline="\n") as fo:
                n = write_pool(args.cache, fo)
        if not n:
            raise SystemExit("no paper records found in cache or gallery")
    print(f"wrote {n} records → {output} ({output.stat().st_size/1e6:.1f}MB)")


def write_pool(cache, fo):
    n = 0
    seen = set()
    have = set()
    for f in sorted(cache.glob("*.json")):
        m = re.fullmatch(r"([a-z0-9]+)(\d{4})", f.stem)
        if not m:
            continue
        venue, year = m.group(1), int(m.group(2))
        try:
            records = paperlists_records(f.read_bytes())
        except ValueError as e:
            raise SystemExit(f"invalid Paper Copilot cache: {f.name}: {e}") from e
        for r in records:
            status = text_value(r.get("status", ""))
            award = text_value(r.get("award", ""))
            rating = mean_rating(r)
            status_tier = tier(status)
            reviewers = r.get("reviewers") or ""
            if isinstance(reviewers, list):
                n_reviews = len(reviewers)
            else:
                n_reviews = len([x for x in str(reviewers).split(";") if x])
            rec = {
                "venue": venue,
                "venue_name": VENUE_LABELS.get(venue, venue.upper()),
                "year": year,
                "id": text_value(r.get("id", "")),
                "title": text_value(r.get("title", "")).strip(),
                "status": status,
                "award": award,
                "tier": max(status_tier, tier(award)) if status_tier else 0,
                "track": text_value(r.get("track", "")),
                "area": text_value(r.get("primary_area", "")),
                "keywords": text_value(r.get("keywords", "")),
                "tldr": text_value(r.get("tldr", "")),
                "abstract": text_value(r.get("abstract", ""))[:600],
                "rating": rating,
                "n_reviews": n_reviews,
                "quality_signal": "review_score" if rating is not None else "venue_status",
                "source": "paperlists",
                "url": r.get("openreview") or r.get("site", "") or r.get("pdf", ""),
            }
            if rec["title"]:
                have.add((venue, year))
                key = record_key(rec)
                if key not in seen:
                    fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    seen.add(key)
                    n += 1
    return n + gallery_fallback(fo, seen, have)


GALLERY_POOL = ROOT / "third_party" / "topconf-gallery" / "data" / "pool"
GALLERY_VENUE = {
    "aaai": "aaai", "acl": "acl", "cvpr": "cvpr", "eccv": "eccv", "iclr": "iclr",
    "icml": "icml", "neurips": "nips", "nips": "nips",
}


def gallery_fallback(fo, seen, have):
    """Accepted-paper lists from the figure gallery for venue-years missing from the cache (title + link only)."""
    added = defaultdict(int)
    for f in sorted(GALLERY_POOL.glob("*_20*.jsonl")):
        match = re.fullmatch(r"([a-z]+)_(20\d{2})(?:_20\d{2})?", f.stem)
        if not match or match[1] not in GALLERY_VENUE:
            continue
        v = GALLERY_VENUE[match[1]]
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            # Multi-year lists bundle records. Each row chooses its own cache precedence.
            year = int(r.get("year") or match[2])
            if (v, year) in have:
                continue
            status = (r.get("accept_tier") or r.get("award") or "Accept").strip() or "Accept"
            rec = {"venue": v, "venue_name": VENUE_LABELS.get(v, v.upper()), "year": year,
                   "id": r.get("id", ""), "title": r.get("title", "").strip(), "status": status,
                   "award": r.get("award", ""), "tier": max(1, tier(status)), "track": "main", "area": "",
                   "keywords": "", "tldr": "", "abstract": "", "rating": None, "n_reviews": 0,
                   "quality_signal": "venue_status", "url": r.get("page", ""), "source": "gallery-pool"}
            if rec["title"] and record_key(rec) not in seen:
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                seen.add(record_key(rec))
                added[(v, year)] += 1
    for v, year in sorted(added):
        print(f"  fallback {v}{year}: gallery pool (accepted titles only)")
    return sum(added.values())


def load(pool=None):
    with gzip.open(pool or POOL, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def match(rec, pat):
    text = " ".join([rec.get("title", ""), rec.get("keywords", ""), rec.get("area", ""),
                      rec.get("tldr", ""), rec.get("abstract", "")])
    return re.search(pat, text, re.I) is not None


def search(args):
    st = {s.strip().lower() for s in args.status.split(",") if s.strip()}
    vf = venue_filter(args.venue)
    sf = venue_filter(args.source)
    hits = [r for r in load(args.pool) if match(r, args.query)
            and (not vf or r.get("venue") in vf) and (not args.year or r["year"] == args.year)
            and (not sf or r.get("source") in sf)
            and (not st or any(s in r["status"].lower() for s in st))]
    hits.sort(key=lambda r: (r["tier"], r["rating"] or 0, r["year"]), reverse=True)
    for r in hits[:args.n]:
        rating = r['rating'] if r['rating'] is not None else '-'
        print(f"[{r['venue']}{r['year']} {r.get('source', '-')} {r['status']:<9} {rating:>4}] {r['title']}  {r['url']}")
    print(f"-- {len(hits)} matches", file=sys.stderr)


def stats(args):
    g = defaultdict(list)
    for r in load(args.pool):
        if match(r, args.query):
            g[(r["venue"], r["year"])].append(r)
    print("venue year  total  accepted  oral+spot  mean_rating(accepted)  mean_rating(rejected)")
    for (v, y), rs in sorted(g.items()):
        acc = [r for r in rs if r["tier"] > 0]; rej = [r for r in rs if r["tier"] == 0]
        top = [r for r in rs if r["tier"] >= 2]
        mr = lambda xs: f"{statistics.mean([r['rating'] for r in xs if r['rating'] is not None]):.2f}" if any(r["rating"] is not None for r in xs) else "-"
        print(f"{v:5s} {y}  {len(rs):5d}  {len(acc):8d}  {len(top):9d}  {mr(acc):>21}  {mr(rej):>21}")


def list_venues(_args):
    print("core")
    print("  " + ", ".join(f"{v} ({VENUE_LABELS[v]})" for v in CORE_VENUES))
    print("all-major")
    print("  " + ", ".join(f"{v} ({VENUE_LABELS[v]})" for v in ALL_MAJOR_VENUES))


def list_sources(_args):
    for name, role in SOURCES.items():
        print(f"{name}: {role}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("venues"); p.set_defaults(func=list_venues)
    p = sub.add_parser("sources"); p.set_defaults(func=list_sources)
    p = sub.add_parser("fetch"); p.add_argument("--venues", default="core"); p.add_argument("--years", default="2023-2026")
    p.add_argument("--cache", type=Path, default=CACHE)
    p = sub.add_parser("build"); p.add_argument("--cache", type=Path, default=CACHE); p.add_argument("--output", type=Path, default=POOL)
    p = sub.add_parser("search"); p.add_argument("query"); p.add_argument("--venue"); p.add_argument("--year", type=int)
    p.add_argument("--status", default=""); p.add_argument("--source", default=""); p.add_argument("-n", type=int, default=30)
    p.add_argument("--pool", type=Path, default=POOL)
    p = sub.add_parser("stats"); p.add_argument("query"); p.add_argument("--pool", type=Path, default=POOL)
    a = ap.parse_args()
    handlers = {"venues": list_venues, "sources": list_sources, "fetch": fetch, "build": build, "search": search, "stats": stats}
    handlers[a.cmd](a)


if __name__ == "__main__":
    main()
