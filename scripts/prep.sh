#!/usr/bin/env bash
# prep.sh <project> — build the render folder for projects/<project> and print frame count
set -euo pipefail
P="projects/$1"; W="work/$1"; mkdir -p "$W"
cp engine/{render.html,scene.js,characters.js,props.js,crayon.js,cc.js,cc_props.js,cc_kit.js,captions.js} "$W/"
cp -r engine/fonts "$W/"; cp "$P/story.js" "$W/story.js"
VOICE=$(ls "$P"/voice.* | head -1)
[ -f "$P/settings.env" ] && source "$P/settings.env"
DUR=${DUR:-$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VOICE")}
echo "VOICE=$VOICE" > "$W/env"; echo "DUR=$DUR" >> "$W/env"; echo "N=$(python3 -c "print(round($DUR*30))")" >> "$W/env"
echo "MUSIC_LEVEL=${MUSIC_LEVEL:-0.10}" >> "$W/env"; cat "$W/env"
