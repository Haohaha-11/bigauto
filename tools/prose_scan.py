"""BigAuto v1 prose scan: forbidden words, defensive/hedge patterns, paragraph-final limitation sentences.
Follows \\input{} and \\include{} relative to the root manuscript directory (falling back to each file's directory)."""
import argparse
import re
import sys
from pathlib import Path
FORBID = ["novel", "robust", "comprehensive", "significantly", "we believe", "it is worth noting", "to the best of our knowledge",
          "it should be noted", "note that", "importantly", "interestingly", "clearly", "obviously", "we attempt", "we try to", "cannot be excluded"]
DEFENSIVE = [r"\bdoes\s+not\s+(constitute|establish|imply|prove|claim)\b", r"\bdo\s+not\s+(constitute|establish|imply|prove|claim)\b",
             r"\bnot\s+(a|an)\s+(claim|guarantee|proof)\b", r"\bshould\s+not\s+be\s+(interpreted|read|taken)\b",
             r"\bare\s+(merely|only)\s+descriptive\b", r"\bremain(s)?\s+(descriptive|outside|beyond)\s+(the|this)\b",
             r"\bno\s+(sampling[- ]confidence|universal)\s+", r"\bwe\s+do\s+not\s+(claim|assert|argue)\b",
             r"\bcannot\s+(isolate|attribute|establish)\b", r"\brather\s+than\b.*\b(claim|guarantee)",
             r"\bis\s+not\s+(a|an)\s+(definition|guarantee|claim)\b"]
COMMENTS = re.compile(r"\\.|%[^\r\n]*")
INPUT = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")


def _resolve_include(name, root_dir, current_dir):
    for base in (root_dir, current_dir):
        candidate = base / name
        if candidate.is_file():
            return candidate
        if candidate.suffix != ".tex":
            with_tex = base / (name + ".tex")
            if with_tex.is_file():
                return with_tex
    candidate = root_dir / name
    return candidate if candidate.suffix == ".tex" else root_dir / (name + ".tex")


def expand(path, active=None, root_dir=None):
    path = Path(path).resolve()
    if root_dir is None:
        root_dir = path.parent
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
            included = _resolve_include(name, root_dir, path.parent)
            return "\n" + expand(included, active, root_dir) + "\n"

        return INPUT.sub(replace_include, text)
    finally:
        active.remove(path)


def strip(t):
    # Drop LaTeX preamble and trailing \end{document} when scanning full manuscripts.
    begin_doc = re.search(r"\\begin\{document\}", t)
    if begin_doc:
        t = t[begin_doc.end():]
    t = re.sub(r"\\end\{document\}[\s\S]*$", "", t)
    # Strip non-prose environments (display math and verbatim/code listings).
    t = re.sub(
        r"\\begin\{(equation|align|gather|multline|eqnarray|verbatim|lstlisting|minted)\*?\}[\s\S]*?"
        r"\\end\{\1\*?\}",
        " ", t,
    )
    # Strip inline verbatim (\verb|...|) and display math ($$...$$, \[...\]) before inline $...$.
    t = re.sub(r"\\verb\*?([^a-zA-Z\s]).*?\1", "", t)
    t = re.sub(r"\$\$[\s\S]*?\$\$", "$m$", t)
    t = re.sub(r"\\\[[\s\S]*?\\\]", "$m$", t)
    t = re.sub(r"\$[^$]*\$", "$m$", t)
    # Citation keys, cross-refs, labels, paths, bibliography, and code identifiers are not prose.
    # Keep href's second argument so actual claims in link text are still checked.
    options = r"(?:\s*\[[^\]]*\])*"
    t = re.sub(
        r"\\(?:cite|citep|citet|ref|cref|Cref|autoref|nameref|pageref|label|eqref|url|includegraphics|"
        r"input|include|bibliography|bibliographystyle|texttt)\*?"
        + options + r"\s*\{[^}]*\}", "", t,
    )
    t = re.sub(r"\\href" + options + r"\s*\{[^}]*\}", "", t)
    return t


def _forbid_pattern(phrase):
    return r"\b" + r"\s+".join(re.escape(part) for part in phrase.split()) + r"\b"


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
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
            n = len(re.findall(_forbid_pattern(w), t, flags=re.I))
            if n:
                print(f"  FORBID {w!r}: {n}")
                tot[w] = tot.get(w, 0) + n
        sents = re.split(r"(?<=[.!?])\s+", t)
        for s in sents:
            for pat in DEFENSIVE:
                if re.search(pat, s, flags=re.I | re.S):
                    print(f"  REVIEW CANDIDATE (possible defensive wording): {' '.join(s.split())[:220]}"); break
        paras = [p for p in re.split(r"\n\s*\n", t) if len(p.split()) > 40]
        lim = []
        for p in paras:
            # Strip trailing footnotes so paragraph-final sentences ending before \footnote{...} are still caught.
            tail_check = re.sub(r"(?:\s*\\footnote\{[^{}]*\})+\s*$", "", p.strip())
            if re.search(r"(limit|cannot|does\s+not|do\s+not|not\s+(establish|imply|claim))[^.]*\.\s*$", tail_check, flags=re.I):
                lim.append(p)
        print(f"  paragraph-tail review candidates (not verdicts): {len(lim)} of {len(paras)}")
        for paragraph in lim:
            print(f"  REVIEW CANDIDATE (paragraph tail): {' '.join(paragraph.split())[-220:]}")
        limitation_count += len(lim)
    print("\nTOTAL FORBID:", tot)
    print(f"REVIEW CANDIDATES: {limitation_count} paragraph tails; assess claims and evidence before editing.")
    return int(args.check and bool(tot))


if __name__ == "__main__":
    raise SystemExit(main())
