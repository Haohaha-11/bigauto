#!/bin/bash
CODEX=/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex
cd "$(dirname "$0")"
for d in ijar_hero cn_hero smpt_hero jiis_hero ijar_workflow cn_workflow smpt_closedloop cn_contract; do
  ( cd $d && [ -f candidate-3.png ] || $CODEX exec --sandbox workspace-write -C "$PWD" --skip-git-repo-check "$(cat prompt.txt)" < /dev/null > run.log 2>&1; echo "$d: $(ls candidate-*.png 2>/dev/null | wc -l) candidates" )
done
echo ALLDONE
