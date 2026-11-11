#!/usr/bin/env bash
# Install BigAuto into a research project: ba-* skills + the upstream skills they route to.
#
#   bash tools/install.sh <project_dir> [--profile profiles/default.sh] [--dry-run] [--init]
#
# Everything is project-local (<project>/.claude/skills/<name> symlinks); nothing is written to ~/.claude.
# --init also scaffolds Research/ Experiment/ Writing/ and bigauto.yaml from templates/project (existing files kept).
# ARIS skills go through ARIS's installer (third_party/aris/tools/install_aris.sh), which keeps its own
# manifest in <project>/.aris/ and supports --uninstall.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT="" PROFILE="$ROOT/profiles/default.sh" DRY=false INIT=false
while [ $# -gt 0 ]; do
  case "$1" in
    --profile) PROFILE="$2"; shift 2 ;;
    --dry-run) DRY=true; shift ;;
    --init) INIT=true; shift ;;
    -h|--help) sed -n 2,9p "$0"; exit 0 ;;
    *) PROJECT="$1"; shift ;;
  esac
done
[ -n "$PROJECT" ] || { echo "usage: bash tools/install.sh <project_dir> [--dry-run] [--init]" >&2; exit 2; }
mkdir -p "$PROJECT"; PROJECT="$(cd "$PROJECT" && pwd)"
# shellcheck source=/dev/null
source "$PROFILE"
SK="$PROJECT/.claude/skills"
run() { if $DRY; then echo "(dry-run) $*"; else "$@"; fi; }

link() {  # link <src_dir>
  local src="$1" name; name="$(basename "$src")"
  [ -f "$src/SKILL.md" ] || [ "$name" = "ccf-common" ] || [ "$name" = "ccf-latex-templates" ] || return 0
  local dst="$SK/$name"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return 0; fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then echo "skip $name: $dst exists and is not BigAuto's link" >&2; return 0; fi
  run ln -s "$src" "$dst"; echo "link $name"
}

run mkdir -p "$SK" "$PROJECT/.bigauto"
$DRY || printf '%s\n' "$ROOT" > "$PROJECT/.bigauto/root"
echo "== BigAuto skills"
for d in "$ROOT"/skills/*/; do link "${d%/}"; done
echo "== upstream skills"
for pat in "${LINK_DIRS[@]}"; do for d in $ROOT/$pat; do [ -d "$d" ] && link "$d"; done; done
echo "== ARIS (${#ARIS_SKILLS[@]} skills via install_aris.sh)"
ARIS_ARGS=("$PROJECT" --skills "$(IFS=,; echo "${ARIS_SKILLS[*]}")" --platform claude --aris-repo "$ROOT/third_party/aris" --no-doc --quiet)
$DRY && ARIS_ARGS+=(--dry-run)
bash "$ROOT/third_party/aris/tools/install_aris.sh" "${ARIS_ARGS[@]}" </dev/null

if $INIT; then
  echo "== scaffold project"
  if $DRY; then echo "(dry-run) copy templates/project → $PROJECT (no overwrite)"; else
    (cd "$ROOT/templates/project" && find . -type f ! -name .gitkeep | while read -r f; do
      [ -e "$PROJECT/$f" ] || { mkdir -p "$PROJECT/$(dirname "$f")"; cp "$f" "$PROJECT/$f"; echo "  + $f"; }; done)
    (cd "$ROOT/templates/project" && find . -type d | while read -r d; do mkdir -p "$PROJECT/$d"; done)
  fi
fi
cat <<MSG

Done. In $PROJECT start Claude Code and say: "用 bigauto 从选题开始" (or invoke /bigauto).
Cross-model review (ARIS reviewer): one-time setup, see docs/install.md §Reviewer.
Repo tools (paper pool, gallery, fig QA): python "$ROOT/tools/<tool>.py" ...
MSG
