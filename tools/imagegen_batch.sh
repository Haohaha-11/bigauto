#!/usr/bin/env bash

usage() {
  echo 'Usage: bash tools/imagegen_batch.sh FIGURE_DIR [FIGURE_DIR ...]'
  echo 'Each directory needs a prompt.txt requesting candidate-1.png through candidate-3.png.'
}

if [[ $# -eq 0 ]]; then
  usage >&2
  exit 2
fi
if [[ $1 == --help || $1 == -h ]]; then
  usage
  exit 0
fi

codex_bin="${CODEX_BIN:-codex}"
if [[ $codex_bin == */* && $codex_bin != /* && $codex_bin != [a-zA-Z]:/* ]]; then
  codex_bin="$PWD/$codex_bin"
fi
if ! command -v "$codex_bin" >/dev/null; then
  echo 'Local Codex CLI not found on PATH or at CODEX_BIN.' >&2
  exit 2
fi

if command -v sha256sum >/dev/null; then
  checksum=(sha256sum)
elif command -v shasum >/dev/null; then
  checksum=(shasum -a 256)
else
  echo 'A SHA-256 command (sha256sum or shasum) is required.' >&2
  exit 2
fi

candidate_files=(candidate-1.png candidate-2.png candidate-3.png)
stamp=.imagegen-prompt.sha256

complete() {
  local file
  for file in "${candidate_files[@]}"; do
    [[ -s $file && -f $file ]] || return 1
  done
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
    echo "$directory: could not acquire figure lock ($lock)" >&2
    exit 1
  fi
  trap 'rmdir -- "$lock"' EXIT
  digest=$(printf '%s' "$prompt" | "${checksum[@]}") || exit 1
  digest=${digest%% *}
  if [[ -f $stamp && $(<"$stamp") == "$digest" ]] && complete; then
    echo "$directory: three candidates already verified for this prompt"
    exit 0
  fi

  # Preserve previous candidates for review without accepting them as output
  # for a different prompt or an unfinished run.
  old_files=()
  for file in "${candidate_files[@]}" "$stamp"; do
    if [[ -f $file || -L $file ]]; then
      old_files+=("$file")
    fi
  done
  if (( ${#old_files[@]} )); then
    backup=$(mktemp -d ".imagegen-previous.XXXXXX") || exit 1
    mv -- "${old_files[@]}" "$backup/" || exit 1
    echo "$directory: previous outputs saved in $backup"
  fi

  if ! "$codex_bin" exec --sandbox workspace-write -C "$PWD" --skip-git-repo-check -- "$prompt" \
      </dev/null >run.log 2>&1; then
    echo "$directory: local Codex failed; see run.log" >&2
    exit 1
  fi
  if ! complete; then
    echo "$directory: Codex exited without three nonempty candidates; see run.log" >&2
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
