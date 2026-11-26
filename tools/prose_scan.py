"""BigAuto v1 prose scan: forbidden words, defensive/hedge patterns, paragraph-final limitation sentences.
Follows \\input{} and \\include{} relative to each file's directory."""
import argparse
import re
from pathlib import Path
FORBID = ["novel", "robust", "comprehensive", "significantly", "we believe", "it is worth noting", "to the best of our knowledge",
          "it should be noted", "note that", "importantly", "interestingly", "clearly", "obviously", "we attempt", "we try to", "cannot be excluded"]
DEFENSIVE = [r"\bdoes not (constitute|establish|imply|prove|claim)\b", r"\bnot (a|an) (claim|guarantee|proof)\b", r"\bshould not be (interpreted|read|taken)\b",
             r"\bare (merely|only) descriptive\b", r"\bremain(s)? (descriptive|outside|beyond) (the|this)\b", r"\bno (sampling[- ]confidence|universal) \b",
             r"\bwe do not (claim|assert|argue)\b", r"\bcannot (isolate|attribute|establish)\b", r"\brather than\b.*\b(claim|guarantee)", r"\bis not (a|an) (definition|guarantee|claim)\b"]
COMMENTS = re.compile(r"\\.|%[^\r\n]*")
INPUT = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")


def expand(path, active=None):
    path = Path(path).resolve()
    if active is None:
        active = set()
    if path in active:
        raise ValueError(f"cyclic TeX include: {path}")
    active.add(path)
    try:
        text = path.read_text(encoding="utf-8")
        text = COMMENTS.sub(lambda token: "" if token[0].startswith("%") else token[0], text)

        def replace_include(match):
            name = match[1].strip()
            included = path.parent / name
            if not included.is_file() and included.suffix != ".tex":
                included = path.parent / (name + ".tex")
            return "\n" + expand(included, active) + "\n"

        return INPUT.sub(replace_include, text)
    finally:
        active.remove(path)


def strip(t):
    # Citation keys, image paths and link targets are not reader-visible prose.
    # Keep href's second argument so actual claims in link text are still checked.
    options = r"(?:\s*\[[^\]]*\])*"
    t = re.sub(r"\\(?:cite|citep|citet|ref|label|eqref|url|includegraphics|input)\*?"
               + options + r"\s*\{[^}]*\}", "", t)
    t = re.sub(r"\\href" + options + r"\s*\{[^}]*\}", "", t)
    t = re.sub(r"\$[^$]*\$", "$m$", t)
    return t


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+")
    parser.add_argument("--check", action="store_true", help="fail on forbidden words; defensive and paragraph-tail matches are review candidates only")
    args = parser.parse_args()
    tot = {}
    limitation_count = 0
    for f in args.files:
        try:
            t = strip(expand(f))
        except (OSError, UnicodeError, ValueError) as error:
            parser.exit(2, f"prose_scan: {error}\n")
        words = len(re.findall(r"[A-Za-z]+", t))
        print(f"\n##### {f}  ({words} words)")
        for w in FORBID:
            n = len(re.findall(r"\b" + re.escape(w) + r"\b", t, flags=re.I))
            if n:
                print(f"  FORBID {w!r}: {n}")
                tot[w] = tot.get(w, 0) + n
        sents = re.split(r"(?<=[.!?])\s+", t)
        for s in sents:
            for pat in DEFENSIVE:
                if re.search(pat, s, flags=re.I):
                    print(f"  REVIEW CANDIDATE (possible defensive wording): {s.strip()[:220]}"); break
        paras = [p for p in re.split(r"\n\s*\n", t) if len(p.split()) > 40]
        lim = [p for p in paras if re.search(r"(limit|cannot|does not|do not|not (establish|imply|claim))[^.]*\.\s*$", p.strip(), flags=re.I)]
        print(f"  paragraph-tail review candidates (not verdicts): {len(lim)} of {len(paras)}")
        for paragraph in lim:
            print(f"  REVIEW CANDIDATE (paragraph tail): {paragraph.strip()[-220:]}")
        limitation_count += len(lim)
    print("\nTOTAL FORBID:", tot)
    print(f"REVIEW CANDIDATES: {limitation_count} paragraph tails; assess claims and evidence before editing.")
    return int(args.check and bool(tot))


if __name__ == "__main__":
    raise SystemExit(main())
