#!/usr/bin/env python3
"""Check that repo paths and upstream skill names referenced in skills/ and docs/ exist.

  python tools/check_refs.py

Checks backtick-quoted paths that start with a known top-level dir (third_party/, tools/, templates/,
styles/, prompts/, data/, docs/, profiles/, skills/) and `aris:<skill>` / `ccfa:<skill>` references.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPS = ("third_party/", "tools/", "templates/", "styles/", "prompts/", "data/", "docs/", "profiles/", "skills/")
files = sorted(list((ROOT / "skills").rglob("*.md")) + list((ROOT / "docs").glob("*.md")) + [ROOT / "README.md", ROOT / "AGENTS.md"])
bad = []
for f in files:
    if not f.exists():
        continue
    text = f.read_text(encoding="utf-8")
    for m in re.finditer(r"`([^`\s]+)`", text):
        p = m.group(1).rstrip(".,:;）)")
        if p.startswith("ARIS") or text[max(0, m.start() - 5):m.start()] == "ARIS ":
            continue  # ARIS-relative paths are checked below
        if p.startswith(TOPS) and "<" not in p and "*" not in p:
            if not (ROOT / p).exists():
                bad.append((f, p))
    for m in re.finditer(r"\b(aris|ccfa):([a-z0-9-]+)", text):
        kind, name = m.groups()
        if name == "x":
            continue  # notation example
        base = ROOT / "third_party" / ("aris/skills" if kind == "aris" else "ccfa") / name
        if not ((base / "SKILL.md").exists() or (kind == "ccfa" and base.is_dir())):
            bad.append((f, f"{kind}:{name}"))
    for m in re.finditer(r"ARIS `((?:skills|tools|docs)/[^`\s]+)`", text):
        if "/x/" in m.group(1):
            continue
        if not (ROOT / "third_party" / "aris" / m.group(1)).exists():
            bad.append((f, "aris/" + m.group(1)))
for f, p in bad:
    print(f"MISSING  {p}   ({f.relative_to(ROOT)})")
print(f"checked {len(files)} files, {len(bad)} missing")
sys.exit(1 if bad else 0)
