#!/usr/bin/env python3
"""Refresh third_party/ snapshots from the upstream repos listed in third_party/SOURCES.json.

Usage:
  python tools/vendor.py [--cache DIR] [--only name1,name2] [--no-fetch]

Each source is shallow-cloned into the cache (owner_repo/), optionally with sparse checkout,
then copied into third_party/<name>/ using its include / exclude / max_file_mb rules.
Writes third_party/<name>/UPSTREAM.md and third_party/LOCK.json (commit per source).
"""
import argparse, json, re, shutil, subprocess, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TP = ROOT / "third_party"


def glob_re(pat):
    out, i = "", 0
    while i < len(pat):
        c = pat[i]
        if pat.startswith("**/", i):
            out += r"(?:.*/)?"; i += 3; continue
        if pat.startswith("**", i):
            out += r".*"; i += 2; continue
        out += {"*": r"[^/]*", "?": r"[^/]"}.get(c, re.escape(c)); i += 1
    return re.compile(out + r"\Z")


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def ensure_clone(src, cache, fetch):
    d = cache / src["repo"].replace("/", "_")
    url = f"https://github.com/{src['repo']}.git"
    if not d.exists():
        if "sparse" in src:
            git("clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", url, str(d))
        else:
            git("clone", "-q", "--depth", "1", url, str(d))
    elif fetch:
        git("fetch", "-q", "--depth", "1", "origin", "HEAD", cwd=d)
        git("reset", "-q", "--hard", "FETCH_HEAD", cwd=d)
    if "sparse" in src:
        git("sparse-checkout", "set", "--no-cone", *src["sparse"], cwd=d)
        git("checkout", "-q", cwd=d)
    return d


def snapshot(src, clone):
    inc = [glob_re(p) for p in src.get("include", ["**"])]
    exc = [glob_re(p) for p in src.get("exclude", [])]
    cap = src.get("max_file_mb", 2) * 1e6
    dst = TP / src["name"]
    if dst.exists():
        shutil.rmtree(dst)
    kept = dropped_size = dropped_rule = 0
    big = []
    for f in sorted(clone.rglob("*")):
        if not f.is_file() or f.is_symlink():
            continue
        rel = f.relative_to(clone).as_posix()
        if rel.startswith(".git/") or not any(r.match(rel) for r in inc) or any(r.match(rel) for r in exc):
            dropped_rule += 1; continue
        if f.stat().st_size > cap:
            dropped_size += 1; big.append(rel); continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out); kept += 1
    commit = git("rev-parse", "HEAD", cwd=clone)
    lic = next((p.name for p in clone.iterdir() if p.name.upper().startswith(("LICENSE", "COPYING"))), "none found")
    lines = [f"# {src['name']}", "",
             f"- Upstream: https://github.com/{src['repo']}",
             f"- Commit: `{commit}`",
             f"- Snapshot date: {datetime.date.today().isoformat()}",
             f"- License file upstream: {lic}",
             f"- Role in BigAuto: **{src['role']}**",
             f"- What BigAuto uses: {src['use']}", "",
             f"Files kept: {kept}. Dropped by include/exclude rules: {dropped_rule}. "
             f"Dropped for size > {src.get('max_file_mb', 2)} MB: {dropped_size}.", ""]
    if big:
        lines += ["Large files left upstream (fetch from the commit above if needed):", ""]
        lines += [f"- `{b}`" for b in big[:40]]
        if len(big) > 40:
            lines.append(f"- ... and {len(big) - 40} more")
    lines += ["", "Do not edit files here; BigAuto adaptations live in `skills/`. Refresh with `python tools/vendor.py --only "
              + src["name"] + "`."]
    (dst / "UPSTREAM.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return commit, kept, dropped_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(Path.home() / ".cache" / "bigauto" / "src"))
    ap.add_argument("--only", default="")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((TP / "SOURCES.json").read_text(encoding="utf-8"))
    known = {src["name"] for src in cfg["sources"]}
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    unknown = sorted(only - known)
    if unknown:
        raise SystemExit(f"unknown --only source(s): {', '.join(unknown)}; known: {', '.join(sorted(known))}")
    lock_path = TP / "LOCK.json"
    lock = json.loads(lock_path.read_text(encoding="utf-8")) if lock_path.exists() else {}
    for src in cfg["sources"]:
        if only and src["name"] not in only:
            continue
        clone = ensure_clone(src, cache, not a.no_fetch)
        commit, kept, big = snapshot(src, clone)
        lock[src["name"]] = {"repo": src["repo"], "commit": commit, "files": kept}
        print(f"{src['name']:24s} {commit[:10]}  kept {kept:5d}  big-dropped {big}")
    lock_path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
