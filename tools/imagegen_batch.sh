#!/usr/bin/env bash

usage() {
  echo 'Usage: bash tools/imagegen_batch.sh [--backend codex|gemini] [--reference IMAGE ...] FIGURE_DIR [FIGURE_DIR ...]'
  echo 'Backends: codex (Codex CLI, CODEX_BIN) or gemini (Antigravity CLI agy, AGY_BIN). Default: IMAGEGEN_BACKEND, else whichever is installed, codex first.'
  echo 'Provide --reference once per image to attach the same style references to these runs.'
  echo 'Each directory needs a prompt.txt requesting candidate-1.png through candidate-3.png.'
}

if [[ ${1:-} == --help || ${1:-} == -h ]]; then
  usage
  exit 0
fi

references=()
reference_args=()
backend=${IMAGEGEN_BACKEND:-}
while [[ ${1:-} == --reference || ${1:-} == --backend ]]; do
  if [[ $1 == --backend ]]; then
    if [[ $# -lt 2 ]]; then
      echo '--backend needs codex or gemini.' >&2
      exit 2
    fi
    backend=$2
    shift 2
    continue
  fi
  if [[ $# -lt 2 || ! -s $2 || ! -f $2 || ! -r $2 ]]; then
    echo 'Each --reference needs a readable, nonempty image file.' >&2
    exit 2
  fi
  # Resolve before changing to each figure directory.
  parent=$(cd -- "$(dirname -- "$2")" && pwd -P) || exit 2
  reference="$parent/$(basename -- "$2")"
  references+=("$reference")
  reference_args+=(--image "$reference")
  shift 2
done
if [[ ${1:-} == -- ]]; then
  shift
fi
if [[ $# -eq 0 ]]; then
  usage >&2
  exit 2
fi

resolve_bin() {
  local bin=$1
  if [[ $bin == *\\* ]]; then
    if command -v cygpath >/dev/null 2>&1; then
      bin=$(cygpath -u "$bin")
    else
      bin=${bin//\\//}
    fi
  fi
  if [[ $bin == */* && $bin != /* && $bin != [a-zA-Z]:/* ]]; then
    bin="$PWD/$bin"
  fi
  printf '%s' "$bin"
}

codex_bin=$(resolve_bin "${CODEX_BIN:-codex}")
agy_bin=$(resolve_bin "${AGY_BIN:-agy}")
if [[ -z $backend ]]; then
  backend=codex
  if ! command -v "$codex_bin" >/dev/null && command -v "$agy_bin" >/dev/null; then
    backend=gemini
  fi
fi
case $backend in
  codex)
    if ! command -v "$codex_bin" >/dev/null; then
      echo 'Local Codex CLI not found on PATH or at CODEX_BIN.' >&2
      exit 2
    fi ;;
  gemini)
    if ! command -v "$agy_bin" >/dev/null; then
      echo 'Antigravity CLI (agy) not found on PATH or at AGY_BIN.' >&2
      exit 2
    fi ;;
  *)
    echo "Unknown backend: $backend (use codex or gemini)." >&2
    exit 2 ;;
esac

agy_settings='{"permissions":{"allow":["command(ls)","command(file)","command(cp)","command(mv)","command(sips)","command(convert)","command(magick)"]}}'

# Each backend must read the reference images themselves, not just their names.
generate() {
  if [[ $backend == codex ]]; then
    "$codex_bin" exec --sandbox workspace-write -C "$PWD" --skip-git-repo-check ${reference_args[@]+"${reference_args[@]}"} -- "$prompt"
    return
  fi
  local request=$prompt index=0 reference copy
  rm -rf -- .imagegen-refs
  if (( ${#references[@]} )); then
    mkdir .imagegen-refs || return 1
    request+=$'\n\nReference images. Pass every one of these files to the image generation tool as an input image:'
    for reference in "${references[@]}"; do
      index=$((index + 1))
      copy=".imagegen-refs/$index-$(basename -- "$reference")"
      cp -- "$reference" "$copy" || return 1
      request+=$'\n'"$PWD/$copy"
    done
  fi
  request+=$'\n\nThe current directory is '"$PWD"$'. Run each shell command on its own, without chaining, and use only ls, file, cp, mv, sips, convert or magick.'
  # Headless agy denies shell commands; allow just what saving the images needs.
  "$agy_bin" --mode accept-edits --add-dir "$PWD" --settings "$agy_settings" -p "$request"
}

if command -v sha256sum >/dev/null; then
  checksum=(sha256sum)
elif command -v shasum >/dev/null; then
  checksum=(shasum -a 256)
else
  echo 'A SHA-256 command (sha256sum or shasum) is required.' >&2
  exit 2
fi

python_bin=$(resolve_bin "${PYTHON_BIN:-python}")
if ! command -v "$python_bin" >/dev/null || ! "$python_bin" -c 'from PIL import Image' >/dev/null 2>&1; then
  echo 'Python with Pillow is required to validate candidate PNGs; set PYTHON_BIN if needed.' >&2
  exit 2
fi

candidate_files=(candidate-1.png candidate-2.png candidate-3.png)
stamp=.imagegen-prompt.sha256

complete() {
  local file
  for file in "${candidate_files[@]}"; do
    [[ -s $file && -f $file ]] || return 1
  done
  # A nonempty error page or a truncated PNG is not a generated figure.
  "$python_bin" - "${candidate_files[@]}" <<'PY'
import sys
from PIL import Image
try:
    for filename in sys.argv[1:]:
        with Image.open(filename) as image:
            if image.format != "PNG":
                raise ValueError(f"{filename}: expected PNG")
            image.verify()
        with Image.open(filename) as image:
            image.load()
except (OSError, ValueError, SyntaxError) as error:
    print(f"Invalid candidate image: {error}", file=sys.stderr)
    raise SystemExit(1)
PY
}

run_figure() (
  directory=$1
  cd -- "$directory" || exit 1
  if [[ ! -s prompt.txt || ! -f prompt.txt ]]; then
    echo "$directory: missing or empty prompt.txt" >&2
    exit 1
  fi
  prompt=$(<prompt.txt)
  if [[ -z ${prompt//[[:space:]]/} ]]; then
    echo "$directory: missing or empty prompt.txt" >&2
    exit 1
  fi
  lock=.imagegen-active
  if ! mkdir "$lock" 2>/dev/null; then
    echo "$directory: could not acquire figure lock ($PWD/$lock)" >&2
    if [[ -d $lock ]]; then
      if [[ -r $lock/owner.txt ]]; then
        echo 'Recorded owner (diagnostic only; do not infer inactivity from PID alone):' >&2
        cat -- "$lock/owner.txt" >&2
      else
        echo 'owner metadata unavailable (legacy lock or interrupted acquisition).' >&2
      fi
      echo 'Check the recorded host, batch process and Codex child processes. No lock was removed.' >&2
      echo 'Only after confirming no task is using this figure directory, recover in Bash with:' >&2
      printf '  rm -f -- %q\n' "$PWD/$lock/owner.txt" >&2
      printf '  rmdir -- %q\n' "$PWD/$lock" >&2
      echo 'Then rerun the original command. Leave the lock intact if ownership is uncertain.' >&2
    else
      echo 'Lock directory could not be created; check the path and write permissions.' >&2
    fi
    exit 1
  fi
  cleanup_lock() {
    result=$?
    if ! rm -f -- "$lock/owner.txt" || ! rmdir -- "$lock"; then
      echo "$directory: could not clean owned lock; inspect $PWD/$lock before retrying." >&2
      [[ $result -ne 0 ]] || result=1
    fi
    exit "$result"
  }
  trap cleanup_lock EXIT
  # BASHPID identifies this per-figure subshell; it is diagnostic, not a lease.
  owner_pid=${BASHPID:-$$}
  owner_host=$(hostname 2>/dev/null || printf 'unknown')
  owner_started=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || printf 'unknown')
  if ! printf 'pid=%s\nhost=%s\nstarted_utc=%s\n' "$owner_pid" "$owner_host" "$owner_started" > "$lock/owner.txt"; then
    echo "$directory: could not record lock owner." >&2
    exit 1
  fi
  # The same prompt with a changed reference must produce a fresh candidate set.
  reference_hashes=()
  for reference in ${references[@]+"${references[@]}"}; do
    reference_hash=$("${checksum[@]}" < "$reference") || exit 1
    reference_hashes+=("${reference_hash%% *}")
  done
  if (( ${#references[@]} )); then
    prompt="Use the attached images as visual style inputs to native image generation."$'\n\n'"$prompt"
  fi
  digest=$({
    printf '%s' "$prompt"
    if [[ $backend != codex ]]; then printf '\0backend=%s' "$backend"; fi
    if (( ${#reference_hashes[@]} )); then
      printf '\0%s' "${reference_hashes[@]}"
    fi
  } | "${checksum[@]}") || exit 1
  digest=${digest%% *}
  if [[ -f $stamp && $(<"$stamp") == "$digest" ]] && complete; then
    echo "$directory: three candidates already verified for these inputs"
    exit 0
  fi

  # Preserve previous candidates for review without accepting them as output
  # for a different prompt or an unfinished run.
  old_files=()
  for file in "${candidate_files[@]}" "$stamp" run.log; do
    if [[ -f $file || -L $file ]]; then
      old_files+=("$file")
    fi
  done
  if (( ${#old_files[@]} )); then
    backup=$(mktemp -d ".imagegen-previous.XXXXXX") || exit 1
    mv -- "${old_files[@]}" "$backup/" || exit 1
    echo "$directory: previous outputs saved in $backup"
  fi

  if ! generate </dev/null >run.log 2>&1; then
    echo "$directory: $backend backend failed; see run.log, or retry with another --backend" >&2
    exit 1
  fi
  if ! complete; then
    echo "$directory: $backend exited without three valid PNG candidates; see run.log" >&2
    exit 1
  fi
  printf '%s\n' "$digest" >"$stamp" || exit 1
  echo "$directory: three candidates generated"
)

status=0
for directory in "$@"; do
  run_figure "$directory" || status=1
done
exit "$status"
