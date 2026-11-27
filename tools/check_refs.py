#!/usr/bin/env python3
"""Check that repo paths, relative skill references, and profile entries referenced in skills/ and docs/ exist.

  python tools/check_refs.py

Checks:
- backtick-quoted paths (standalone or inside commands) starting with a known top-level dir
  (third_party/, tools/, templates/, styles/, prompts/, data/, docs/, profiles/, skills/)
- relative `references/...` links inside `skills/`
- `aris:<skill>` / `ccfa:<skill>` references and their coverage in `profiles/default.sh`
- `tools/...` paths mentioned in `third_party/SOURCES.json`.
"""
import json, re, shlex, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPS = ("third_party/", "tools/", "templates/", "styles/", "prompts/", "data/", "docs/", "profiles/", "skills/")
files = sorted(list((ROOT / "skills").rglob("*.md")) + list((ROOT / "docs").glob("*.md")) + [ROOT / "README.md", ROOT / "AGENTS.md"])


def load_default_profile():
    text = (ROOT / "profiles" / "default.sh").read_text(encoding="utf-8")
    text = re.sub(r"#[^\n]*", "", text)
    aris = set()
    link_dirs = []
    m = re.search(r"ARIS_SKILLS=\(([^)]*)\)", text, re.S)
    if m:
        aris = set(shlex.split(m.group(1)))
    m = re.search(r"LINK_DIRS=\(([^)]*)\)", text, re.S)
    if m:
        link_dirs = shlex.split(m.group(1))
    linked_names = set()
    for pat in link_dirs:
        for d in ROOT.glob(pat):
            if d.is_dir():
                linked_names.add(d.name)
    return aris, linked_names


def check_repo_token(token):
    p = token.strip("\"'").rstrip(".,:;）)")
    if p.startswith(TOPS) and not any(ch in p for ch in "<>*${}"):
        return p if not (ROOT / p).exists() else None
    return None


profile_aris, profile_linked = load_default_profile()
bad = []
for f in files:
    if not f.exists():
        continue
    text = f.read_text(encoding="utf-8")
    in_skills = ROOT / "skills" in f.parents
    skill_root = (ROOT / "skills" / f.relative_to(ROOT / "skills").parts[0]) if in_skills else f.parent
    for m in re.finditer(r"`([^`\n]+)`", text):
        span = m.group(1).strip()
        if span.startswith("ARIS") or text[max(0, m.start() - 5):m.start()] == "ARIS ":
            continue  # ARIS-relative paths are checked below
        tokens = span.split()
        for tok in tokens:
            missing = check_repo_token(tok)
            if missing:
                bad.append((f, missing))
            if in_skills and len(tokens) == 1:
                rel = tok.rstrip(".,:;）)")
                if rel.startswith("references/") and not any(ch in rel for ch in "<>*"):
                    if not ((f.parent / rel).exists() or (skill_root / rel).exists()):
                        # Check if the same line refers to an upstream ccfa:<skill> whose references/ holds this file.
                        line_start = text.rfind("\n", 0, m.start()) + 1
                        line_end = text.find("\n", m.end())
                        line = text[line_start:(len(text) if line_end == -1 else line_end)]
                        ccfa_hits = re.findall(r"\bccfa:([a-z0-9-]+)", line)
                        if not any((ROOT / "third_party" / "ccfa" / c / rel).exists() for c in ccfa_hits):
                            bad.append((f, rel))
    if in_skills:
        for m in re.finditer(r"\]\((references/[^)\s]+)\)", text):
            rel = m.group(1)
            if not any(ch in rel for ch in "<>*") and not ((f.parent / rel).exists() or (skill_root / rel).exists()):
                bad.append((f, rel))
    for m in re.finditer(r"\b(aris|ccfa):([a-z0-9-]+)", text):
        kind, name = m.groups()
        if name == "x":
            continue  # notation example
        base = ROOT / "third_party" / ("aris/skills" if kind == "aris" else "ccfa") / name
        if not ((base / "SKILL.md").exists() or (kind == "ccfa" and base.is_dir())):
            bad.append((f, f"{kind}:{name}"))
        elif in_skills:
            if kind == "aris" and name not in profile_aris:
                bad.append((f, f"profiles/default.sh missing ARIS_SKILLS entry: {name}"))
            elif kind == "ccfa" and name not in profile_linked:
                bad.append((f, f"profiles/default.sh missing LINK_DIRS match: {name}"))
    for m in re.finditer(r"ARIS `((?:skills|tools|docs)/[^`\s]+)`", text):
        if "/x/" in m.group(1):
            continue
        if not (ROOT / "third_party" / "aris" / m.group(1)).exists():
            bad.append((f, "aris/" + m.group(1)))

sources_file = ROOT / "third_party" / "SOURCES.json"
if sources_file.is_file():
    data = json.loads(sources_file.read_text(encoding="utf-8"))
    for src in data.get("sources", []):
        for m in re.finditer(r"\b(tools/[A-Za-z0-9_./-]+)", src.get("use", "")):
            p = m.group(1).rstrip(".,:;)")
            if not (ROOT / p).exists():
                bad.append((sources_file, p))

for f, p in bad:
    print(f"MISSING  {p}   ({f.relative_to(ROOT)})")
print(f"checked {len(files)} files, {len(bad)} missing")
sys.exit(1 if bad else 0)
