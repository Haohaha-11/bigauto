#!/usr/bin/env python3
"""Compare a passage of ours with the same passage in similar papers (ba-writing step 1-2).

  python tools/prose_compare.py fetch 2512.14614 2508.13009 --out Writing/refs/abstract   # arXiv abstracts
  python tools/prose_compare.py compare Writing/refs/abstract --ours draft.txt

A reference folder holds one .txt per paper. Add intros or other sections by hand as .txt files.
The numbers locate differences to look at. They are not targets to hit.
"""
import argparse
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ATOM = "{http://www.w3.org/2005/Atom}"
API = "https://export.arxiv.org/api/query?"
COLUMNS = ("words", "words/sent", "numbers", "parens", "dashes", "names")


def clean(text):
    """Drop header lines, LaTeX markup and URLs so that only prose is counted."""
    text = re.sub(r"^#.*$", "", text, flags=re.M)
    text = re.sub(r"(?<!\\)%.*", "", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\\(?:cite\w*|ref|label|url)\*?(?:\[[^]]*\])*\{[^}]*\}", "", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", "", text).replace(r"\%", "%")
    return re.sub(r"\s+", " ", re.sub(r"[{}$~]", " ", text)).strip()


def sentences(text):
    text = re.sub(r"\b(e\.g|i\.e|et al|vs|Fig|Eq|Sec|cf)\.", r"\1", text)
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[\"'(A-Z0-9])", text) if re.search(r"\w", s)]


def profile(text):
    text = clean(text)
    words = re.findall(r"[A-Za-z0-9][\w.,%×+/'-]*", text)
    count = max(1, len(sentences(text)))
    # Mixed-case or all-caps tokens approximate system names and acronyms.
    names = {w for w in re.findall(r"\b[A-Za-z][\w-]*\b", text)
             if re.search(r"[a-z][A-Z]|[A-Z]{2}", w)}
    return {"words": len(words), "words/sent": round(len(words) / count, 1),
            "numbers": len(re.findall(r"(?<![\w.])\d[\d,.]*", text)),
            "parens": text.count("("),
            "dashes": len(re.findall(r"—|–(?!\d)|---| -- ", text)), "names": len(names)}


def fetch(args):
    out = Path(args.out)
    query = urllib.parse.urlencode({"id_list": ",".join(args.ids), "max_results": len(args.ids)})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(API + query, timeout=40) as response:
                root = ET.fromstring(response.read())
            break
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as exc:
            print(f"arXiv request failed: {exc}", file=sys.stderr)
            if attempt == 2:
                return 1
            time.sleep(5 * (attempt + 1))
    out.mkdir(parents=True, exist_ok=True)
    found = set()
    for entry in root.iter(ATOM + "entry"):
        url, summary = entry.findtext(ATOM + "id", ""), entry.findtext(ATOM + "summary", "")
        if "/abs/" not in url or not summary.strip():
            continue
        arxiv_id = url.split("/abs/")[-1]
        found.add(re.sub(r"v\d+$", "", arxiv_id))
        title = " ".join(entry.findtext(ATOM + "title", "").split())
        path = out / (arxiv_id.replace("/", "_") + ".txt")
        path.write_text(f"# {title}\n# {url}\n\n{' '.join(summary.split())}\n", encoding="utf-8")
        print(f"{arxiv_id:16s} {title}")
    missing = [i for i in args.ids if re.sub(r"v\d+$", "", i) not in found]
    if missing:
        print("not found: " + ", ".join(missing), file=sys.stderr)
    return int(bool(missing))


def compare(args):
    ours_path = Path(args.ours)
    paths = [p for p in sorted(Path(args.refs).glob("*.txt")) if p.resolve() != ours_path.resolve()]
    if not paths or not ours_path.is_file():
        print("need at least one .txt reference and an existing --ours file", file=sys.stderr)
        return 2
    rows = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        title = re.match(r"#\s*(.+)", text)
        rows.append((title.group(1) if title else path.stem, profile(text), clean(text)))
    ours_text = ours_path.read_text(encoding="utf-8")
    ours = profile(ours_text)
    print("| | " + " | ".join(COLUMNS) + " |\n|---|" + "---:|" * len(COLUMNS))
    line = lambda name, p: print(f"| {name} | " + " | ".join(f"{p[c]:g}" for c in COLUMNS) + " |")
    for name, p, _ in sorted(rows, key=lambda r: r[1]["words"]):
        line(name[:60].replace("|", "/"), p)
    line(f"**median of {len(rows)}**", {c: statistics.median(r[1][c] for r in rows) for c in COLUMNS})
    line("**ours**", ours)
    print("\nOpening sentences:\n")
    for name, text in [("ours", clean(ours_text))] + [(r[0], r[2]) for r in rows]:
        print(f"- {name[:60]}: {(sentences(text) or [''])[0]}")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch"); p.add_argument("ids", nargs="+"); p.add_argument("--out", required=True)
    p = sub.add_parser("compare"); p.add_argument("refs"); p.add_argument("--ours", required=True)
    args = ap.parse_args()
    return {"fetch": fetch, "compare": compare}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
