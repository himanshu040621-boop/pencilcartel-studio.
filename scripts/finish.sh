#!/usr/bin/env bash
# finish.sh <project> — join chunks, mix voice + SFX + quiet music, write the final MP4
set -euo pipefail
bash scripts/prep.sh "$1" >/dev/null; W="work/$1"; source "$W/env"
ls out/chunk_*.mp4 | sort | sed "s|^|file '$PWD/|;s|$|'|" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -c copy out/video.mp4
python3 - "$1" <<'PY'
import json,glob,sys
ev=[];seen=set()
for f in sorted(glob.glob('out/cues_*.json')):
    for e in json.load(open(f)):
        k=json.dumps(e,sort_keys=True)
        if k not in seen: seen.add(k); ev.append(e)
json.dump(ev,open('out/cues.json','w'))
print(len(ev),'sfx events')
PY
[ -f engine/sfx/pop.wav ] || python3 engine/sfx.py gen --dir engine/sfx
python3 engine/sfx.py mix --cues out/cues.json --voice "$VOICE" --dur "$DUR" --music auto --sfxdir engine/sfx --music-level "$MUSIC_LEVEL" --out out/mix.wav
ffmpeg -v error -y -i out/mix.wav -t "$DUR" -af "loudnorm=I=-14:TP=-1:LRA=11,aresample=48000" -ac 2 out/norm.wav
ffmpeg -v error -y -i out/video.mp4 -i out/norm.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "out/$1.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "out/$1.mp4"
