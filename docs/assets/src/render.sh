#!/usr/bin/env bash
# Redraw the three README figures: bash docs/assets/src/render.sh
# Needs Chrome and the macOS fonts Times New Roman, Menlo and Bradley Hand. Set CHROME to use another browser path.
set -e
cd "$(dirname "$0")"
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
tmp=$(mktemp -d)
for item in hero:540 expand:784 pipeline:812; do
  name=${item%%:*} height=${item##*:}
  { echo '<!doctype html><meta charset="utf-8"><style>body{margin:0}svg{display:block}</style><body><script>'
    cat fig.js "$name.js"; echo '</script>'; } > "$tmp/$name.html"
  "$chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --user-data-dir="$tmp/profile" --window-size=1400,"$height" --screenshot="$PWD/../$name.png" "file://$tmp/$name.html" 2>/dev/null
done
rm -rf "$tmp"
