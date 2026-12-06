#!/usr/bin/env bash
# Create a new whiteboard video project from the template.
# Usage: new_project.sh <dir> [--vertical | --reel]
set -euo pipefail
DIR="${1:?usage: new_project.sh <dir> [--vertical | --reel]}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TPL="$HERE/../assets/template"
if [[ -e "$DIR/script.json" ]]; then echo "$DIR already has a script.json, not overwriting" >&2; exit 1; fi
mkdir -p "$DIR"
cp "$TPL/config.json" "$TPL/script.json" "$TPL/voice.json" "$TPL/scenes.js" "$TPL/brief.md" "$DIR/"
cp "$TPL/gitignore.txt" "$DIR/.gitignore"
NAME="$(basename "$DIR")"
python3 - "$DIR/config.json" "$NAME" "${2:-}" <<'PY'
import json, sys
p, name, flag = sys.argv[1], sys.argv[2], sys.argv[3]
c = json.load(open(p)); c["name"] = name
if flag == "--vertical": c["width"], c["height"], c["captionBottom"] = 1080, 1920, 120
if flag == "--reel":
    # Facebook Reels rules: 1080x1920 @ 30 fps, 15-30 s, safe frame (top 14%, bottom 35%, sides 6% clear),
    # large word-by-word subtitles inside the safe frame, asian hand drawing.
    c.update(width=1080, height=1920, fps=30, pan=0.5, minSeconds=15, maxSeconds=30,
             safe={"top": 0.14, "bottom": 0.35, "side": 0.06},
             captionMode="words", captionY=1150, captionBand=170, captionSize=72,
             captionMaxChars=16, captionMaxWords=3, captionHighlight="#2f9a58",
             hand="asian", handScale=2.2, transition="push", paper="whiteboard",
             music={"file": "music.wav", "gainDb": -16, "duck": True},
             sfx={"file": "sfx.wav", "gainDb": -10}, drift=0.02)
json.dump(c, open(p, "w"), indent=2)
PY
case "${2:-}" in --vertical) SIZE=1080x1920 ;; --reel) SIZE="1080x1920 Facebook Reel" ;; *) SIZE=1920x1080 ;; esac
echo "created $DIR ($SIZE)"
