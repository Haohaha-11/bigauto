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
# Git Bash launched from Windows can otherwise pick up Windows sort/find.
case "$(uname -s)" in
  MINGW*|MSYS*)
    export PATH="$(dirname "$BASH"):$PATH"
    # Git Bash otherwise silently copies directories when native links are unavailable.
    msys_options=()
    for option in ${MSYS:-}; do
      case "$option" in winsymlinks:*) ;; *) msys_options+=("$option") ;; esac
    done
    export MSYS="${msys_options[*]} winsymlinks:nativestrict"
    ;;
esac
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT_HOST="$ROOT"
if command -v cygpath >/dev/null 2>&1; then ROOT_HOST="$(cygpath -m "$ROOT")"; fi
PROJECT="" PROFILE="$ROOT/profiles/default.sh" DRY=false INIT=false
usage_error() { echo "安装参数错误：$*" >&2; exit 2; }
while [ $# -gt 0 ]; do
  case "$1" in
    --profile)
      [ $# -ge 2 ] && [ -n "$2" ] && [[ "$2" != --* ]] || usage_error "--profile 需要配置文件路径"
      PROFILE="$2"; shift 2 ;;
    --dry-run) DRY=true; shift ;;
    --init) INIT=true; shift ;;
    -h|--help) sed -n 2,9p "$0"; exit 0 ;;
    --)
      shift
      [ $# -eq 1 ] && [ -z "$PROJECT" ] || usage_error "只能指定一个项目目录"
      PROJECT="$1"; shift ;;
    -*) usage_error "未知选项 $1" ;;
    *)
      [ -z "$PROJECT" ] || usage_error "只能指定一个项目目录"
      PROJECT="$1"; shift ;;
  esac
done
[ -n "$PROJECT" ] || usage_error "需要项目目录；用 --help 查看用法"
[ -f "$PROFILE" ] && [ -r "$PROFILE" ] || usage_error "无法读取配置文件 $PROFILE"
# Validate the profile before creating any project files.
# shellcheck source=/dev/null
source "$PROFILE" || usage_error "配置文件执行失败：$PROFILE"
for array_name in ARIS_SKILLS LINK_DIRS; do
  declaration="$(declare -p "$array_name" 2>/dev/null)" || usage_error "配置缺少数组 $array_name"
  [[ "$declaration" == "declare -a "* ]] || usage_error "$array_name 必须是数组"
done
[ "${#ARIS_SKILLS[@]}" -gt 0 ] || usage_error "ARIS_SKILLS 不能为空"
if command -v cygpath >/dev/null 2>&1; then PROJECT="$(cygpath -u "$PROJECT")"; fi
[ ! -e "$PROJECT" ] || [ -d "$PROJECT" ] || usage_error "项目路径不是目录：$PROJECT"
if [ ! -e "$PROJECT" ]; then
  case "$PROJECT" in /*|[A-Za-z]:/*) ;; *) PROJECT="$PWD/$PROJECT" ;; esac
else
  PROJECT="$(cd -- "$PROJECT" && pwd)"
fi
SK="$PROJECT/.claude/skills"
run() { if $DRY; then echo "(dry-run) $*"; else "$@"; fi; }

link_conflicts=0
check_link() {  # check_link <src_dir>; preflight must not mutate the project.
  local src="$1" name; name="$(basename "$src")"
  [ -f "$src/SKILL.md" ] || [ "$name" = "ccf-common" ] || [ "$name" = "ccf-latex-templates" ] || return 0
  local dst="$SK/$name"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return 0; fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    echo "安装冲突：$name 的目标不是本仓库链接：${dst}；请核对并保留已有内容。" >&2
    link_conflicts=$((link_conflicts + 1))
  fi
}
for d in "$ROOT"/skills/*/; do check_link "${d%/}"; done
unmatched_link_dirs=0
shopt -s nullglob
for pat in ${LINK_DIRS[@]+"${LINK_DIRS[@]}"}; do
  matched=0
  for d in "$ROOT"/$pat; do
    if [ -d "$d" ]; then
      matched=$((matched + 1))
      check_link "$d"
    fi
  done
  if [ "$matched" -eq 0 ]; then
    echo "配置错误：LINK_DIRS 项未匹配到任何目录：$pat" >&2
    unmatched_link_dirs=$((unmatched_link_dirs + 1))
  fi
done
shopt -u nullglob
if [ "$unmatched_link_dirs" -gt 0 ]; then
  echo "安装取消：配置文件中有 $unmatched_link_dirs 个无效 LINK_DIRS 项，尚未写入项目。" >&2
  exit 2
fi
if [ "$link_conflicts" -gt 0 ]; then
  echo "安装取消：发现 $link_conflicts 个 skill 冲突，尚未写入项目或更改 root 指针。" >&2
  exit 1
fi

link() {  # link <src_dir>; recheck in case the target changed after preflight.
  local src="$1" name; name="$(basename "$src")"
  [ -f "$src/SKILL.md" ] || [ "$name" = "ccf-common" ] || [ "$name" = "ccf-latex-templates" ] || return 0
  local dst="$SK/$name"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return 0; fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    echo "安装冲突：预检后目标发生变化，未覆盖：$dst" >&2; exit 1
  fi
  run ln -s "$src" "$dst"; echo "link $name"
}

aris_scratch="$(mktemp -d)"
aris_runner="$aris_scratch/install_aris.sh"
aris_project="$PROJECT"
trap 'rm -f -- "$aris_runner" "$aris_scratch/probe-link" "$aris_scratch/probe-source" "$aris_scratch/preflight.log"; if [ -d "$aris_scratch/project" ]; then rmdir -- "$aris_scratch/project"; fi; rmdir -- "$aris_scratch"' EXIT
if ! $DRY; then
  printf 'link capability probe\n' > "$aris_scratch/probe-source"
  if ! ln -s "$aris_scratch/probe-source" "$aris_scratch/probe-link" || [ ! -L "$aris_scratch/probe-link" ]; then
    echo "安装取消：无法创建真正的符号链接；Windows 请检查开发者模式或符号链接权限。项目尚未写入；探测位置：$aris_scratch/probe-link" >&2
    exit 1
  fi
fi
if [ ! -d "$PROJECT" ]; then
  aris_project="$aris_scratch/project"
  mkdir -- "$aris_project"
  printf '(preflight) ARIS checks a new project at %s using an empty temporary directory\n' "$PROJECT"
fi
# ARIS records a user-wide fallback pointer even for a project install, and
# its dry run creates a project lock. Keep the local manifest and real install
# locking, but avoid those writes for a project-only install or preview.
if ! awk '
  /^ensure_global_pointer$/ { print ":"; skipped++; next }
  /^acquire_lock$/ { print "if ! $DRY_RUN; then acquire_lock; fi"; locked++; next }
  { print }
  END { if (skipped != 1 || locked != 1) exit 1 }
' "$ROOT/third_party/aris/tools/install_aris.sh" > "$aris_runner"; then
  echo "Cannot prepare the project-local ARIS installer. Check the vendored installer integration." >&2
  exit 1
fi
ARIS_ARGS=("$aris_project" --skills "$(IFS=,; echo "${ARIS_SKILLS[*]}")" --platform claude --aris-repo "$ROOT/third_party/aris" --no-doc)
# Let ARIS resolve dependencies and detect its own conflicts before any project writes.
if ! "$BASH" "$aris_runner" "${ARIS_ARGS[@]}" --dry-run </dev/null > "$aris_scratch/preflight.log" 2>&1; then
  cat "$aris_scratch/preflight.log" >&2
  echo "安装取消：ARIS 预检未通过，尚未写入项目或更改 root 指针。" >&2
  exit 1
fi
$DRY && cat "$aris_scratch/preflight.log"

run mkdir -p "$SK" "$PROJECT/.bigauto"
$DRY || printf '%s\n' "$ROOT_HOST" > "$PROJECT/.bigauto/root"
echo "== BigAuto skills"
for d in "$ROOT"/skills/*/; do link "${d%/}"; done
echo "== upstream skills"
shopt -s nullglob
for pat in ${LINK_DIRS[@]+"${LINK_DIRS[@]}"}; do for d in "$ROOT"/$pat; do [ ! -d "$d" ] || link "$d"; done; done
shopt -u nullglob
echo "== ARIS (${#ARIS_SKILLS[@]} skills via install_aris.sh)"
if ! $DRY; then
  ARIS_ARGS[0]="$PROJECT"
  "$BASH" "$aris_runner" "${ARIS_ARGS[@]}" --quiet </dev/null
fi

if $INIT; then
  echo "== scaffold project"
  if $DRY; then echo "(dry-run) copy templates/project → $PROJECT (no overwrite)"; else
    (cd "$ROOT/templates/project" && find . -type f ! -name .gitkeep ! -path './Experiment/pilot/PILOT.md' ! -path './Experiment/main/EXP_CARD.md' | while read -r f; do
      [ -e "$PROJECT/$f" ] || { mkdir -p "$PROJECT/$(dirname "$f")"; cp "$f" "$PROJECT/$f"; echo "  + $f"; }; done)
    (cd "$ROOT/templates/project" && find . -type d | while read -r d; do mkdir -p "$PROJECT/$d"; done)
  fi
fi
cat <<MSG

Done. In $PROJECT start Claude Code and say: "用 bigauto 从选题开始" (or invoke /bigauto).
Cross-model review (ARIS reviewer): one-time setup, see docs/install.md §Reviewer.
Repo tools (paper pool, gallery, fig QA): python "$ROOT_HOST/tools/<tool>.py" ...
MSG
