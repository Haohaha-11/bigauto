"""BigAuto v1 prose scan: forbidden words, defensive/hedge patterns, paragraph-final limitation sentences.
Usage: python prose_scan.py file.tex [more.tex ...]   (follows \\input{} relative to each file's dir)"""
import re, sys
from pathlib import Path
FORBID = ["novel", "robust", "comprehensive", "significantly", "we believe", "it is worth noting", "to the best of our knowledge",
          "it should be noted", "note that", "importantly", "interestingly", "clearly", "obviously", "we attempt", "we try to", "cannot be excluded"]
DEFENSIVE = [r"\bdoes not (constitute|establish|imply|prove|claim)\b", r"\bnot (a|an) (claim|guarantee|proof)\b", r"\bshould not be (interpreted|read|taken)\b",
             r"\bare (merely|only) descriptive\b", r"\bremain(s)? (descriptive|outside|beyond) (the|this)\b", r"\bno (sampling[- ]confidence|universal) \b",
             r"\bwe do not (claim|assert|argue)\b", r"\bcannot (isolate|attribute|establish)\b", r"\brather than\b.*\b(claim|guarantee)", r"\bis not (a|an) (definition|guarantee|claim)\b"]
def expand(path, seen=None):
    seen = seen or set(); path = Path(path)
    if path in seen or not path.exists(): return ""
    seen.add(path); txt = path.read_text(encoding="utf-8", errors="replace")
    def rep(m):
        f = m.group(1); f = f if f.endswith(".tex") else f + ".tex"
        return "\n" + expand(path.parent / f, seen) + "\n"
    return re.sub(r"\\input\{([^}]+)\}", rep, txt)
def strip(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(cite|citep|citet|ref|label|eqref|url|includegraphics|input)\{[^}]*\}", "", t)
    t = re.sub(r"\$[^$]*\$", "$m$", t)
    return t
def main():
    tot = {}
    for f in sys.argv[1:]:
        t = strip(expand(f)); words = len(re.findall(r"[A-Za-z]+", t))
        print(f"\n##### {f}  ({words} words)")
        for w in FORBID:
            n = len(re.findall(r"\b" + re.escape(w) + r"\b", t, flags=re.I))
            if n: print(f"  FORBID {w!r}: {n}"); tot[w] = tot.get(w, 0) + n
        sents = re.split(r"(?<=[.!?])\s+", t)
        for s in sents:
            for pat in DEFENSIVE:
                if re.search(pat, s, flags=re.I):
                    print(f"  DEFENSIVE: {s.strip()[:220]}"); break
        paras = [p for p in re.split(r"\n\s*\n", t) if len(p.split()) > 40]
        lim = [p for p in paras if re.search(r"(limit|cannot|does not|do not|not (establish|imply|claim))[^.]*\.\s*$", p.strip(), flags=re.I)]
        print(f"  paragraphs ending with a limitation/negation: {len(lim)} of {len(paras)}")
    print("\nTOTAL FORBID:", tot)
if __name__ == "__main__": main()
