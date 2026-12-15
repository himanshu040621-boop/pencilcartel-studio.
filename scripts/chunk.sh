#!/usr/bin/env bash
# chunk.sh <project> <index> <workers> — render one slice of frames and encode it
set -euo pipefail
bash scripts/prep.sh "$1" >/dev/null; W="work/$1"; source "$W/env"
I=$2; K=$3; S=$(( N * I / K )); E=$(( N * (I + 1) / K ))
echo "worker $I/$K frames $S..$E of $N"
START=$S END=$E node engine/render.mjs "$W" "$N"
mkdir -p out; mv "$W/cues.json" "out/cues_$I.json"
ffmpeg -v error -y -framerate 30 -start_number $S -i "$W/frames/%05d.jpg" -frames:v $(( E - S )) \
  -vf hqdn3d=3:3:6:6 -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -r 30 "out/chunk_$(printf %02d $I).mp4"
