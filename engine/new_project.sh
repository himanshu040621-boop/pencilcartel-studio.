#!/usr/bin/env bash
# new_project.sh <projectDir> — create a video project: anim/ (engine copy + story template), audio/, work/, out/
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"; P="${1:?projectDir}"
mkdir -p "$P"/{anim,audio,work,out}
cp "$E"/{render.html,scene.js,characters.js,props.js,crayon.js,cc.js,cc_props.js,cc_kit.js,captions.js} "$P/anim/"
cp -r "$E/fonts" "$P/anim/"
[ -f "$P/work/story_shots.js" ] || cp "$E/story.template.js" "$P/work/story_shots.js"
echo "project ready: $P"
