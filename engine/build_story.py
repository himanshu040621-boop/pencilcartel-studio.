#!/usr/bin/env python3
"""build_story.py — assemble story.js from parts and fill in cues + duration.
Usage: python3 -I build_story.py <project>/anim <cues.json> <voice.wav> part1.js [part2.js ...]
The first part must contain the template header (with __CUES__/__DUR__), the last the assemble block;
or pass a single complete story file. Writes <project>/anim/story.js and checks its syntax with node."""
import json, subprocess, sys
anim, cues, voice, *parts = sys.argv[1:]
c = json.load(open(cues))
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]))
src = ''.join(open(p).read() for p in parts).replace('__CUES__', json.dumps(c)).replace('__DUR__', f'{dur:.2f}')
open(f'{anim}/story.js', 'w').write(src)
subprocess.run(['node', '--check', f'{anim}/story.js'], check=True)
print(f'story.js ok: {len(c)} cues, {dur:.1f}s')
