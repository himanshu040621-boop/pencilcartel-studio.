#!/usr/bin/env python3
"""tts.py — make the narrator voiceover from script.txt with Kokoro (free, offline, runs on CPU).

Every script line is spoken separately and joined with pauses, so the timing of every line is
KNOWN EXACTLY — cues.json is written directly, no alignment needed.

Usage:
  python3 -I tts.py --script script.txt --out-dir <project>/audio [--voice am_michael] [--speed 1.0]
Writes: voice.wav (24 kHz mono), cues.json ([[start, end, text], ...]), voice_meta.json
Script format: one spoken line per row. A blank row = paragraph break (longer pause).
Lines starting with '[' (e.g. [CHAPTER: ...]) are skipped.

Voices (pick by audience): am_michael (default, US male), am_onyx (deep US), am_adam (US),
bm_george (British male — use for UK stories), bm_fable (British). Models live in ~/.cache/pc-studio
(setup.sh downloads them from GitHub).
"""
import argparse, json, os, re, sys
import numpy as np, soundfile as sf

MODELS = os.path.expanduser('~/.cache/pc-studio')

# spell numbers the way a narrator says them only where the script left digits
def speakable(t):
    t = t.replace('%', ' percent').replace('&', ' and ')
    t = re.sub(r'\$(\d[\d,]*)\s*(billion|million|trillion|thousand)', lambda m: m.group(1) + ' ' + m.group(2) + ' dollars', t)
    t = re.sub(r'\$(\d[\d,.]*)', lambda m: m.group(1) + ' dollars', t)
    return t

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--script', required=True); ap.add_argument('--out-dir', required=True)
    ap.add_argument('--voice', default='am_michael'); ap.add_argument('--speed', type=float, default=1.0)
    ap.add_argument('--gap', type=float, default=0.28, help='pause between lines (s)')
    ap.add_argument('--para', type=float, default=0.75, help='pause at a blank row (s)')
    a = ap.parse_args()
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
    lang = 'en-gb' if a.voice.startswith('b') else 'en-us'
    rows = open(a.script, encoding='utf-8').read().split('\n')
    sr = 24000; parts = []; cues = []; t = 0.35; parts.append(np.zeros(int(sr * 0.35), np.float32))
    lines = [(r.strip(), i + 1 < len(rows) and not rows[i + 1].strip()) for i, r in enumerate(rows)]
    n = sum(1 for l, _ in lines if l and not l.startswith('['))
    done = 0
    for line, para_after in lines:
        if not line or line.startswith('['): continue
        audio, sr = k.create(speakable(line), voice=a.voice, speed=a.speed, lang=lang)
        audio = audio.astype(np.float32)
        # trim leading/trailing near-silence so the pauses we add are the real pauses
        nz = np.where(np.abs(audio) > 0.01)[0]
        if len(nz): audio = audio[max(0, nz[0] - int(sr * 0.03)): nz[-1] + int(sr * 0.08)]
        d = len(audio) / sr
        cues.append([round(t, 3), round(t + d, 3), line])
        parts.append(audio); t += d
        gap = a.para if para_after else a.gap
        if line.rstrip().endswith('?'): gap += 0.12
        parts.append(np.zeros(int(sr * gap), np.float32)); t += gap
        done += 1
        if done % 20 == 0: print(f'  {done}/{n} lines', flush=True)
    # extend each cue to the midpoint of the following pause so shots cut on the pause
    for i in range(len(cues) - 1): cues[i][1] = round((cues[i][1] + cues[i + 1][0]) / 2, 3)
    if len(cues) > 1:
        for i in range(1, len(cues)): cues[i][0] = cues[i - 1][1]
    cues[0][0] = 0.0
    wav = np.concatenate(parts + [np.zeros(int(sr * 0.6), np.float32)])
    peak = float(np.max(np.abs(wav))) or 1.0; wav = wav / peak * 0.89
    os.makedirs(a.out_dir, exist_ok=True)
    sf.write(os.path.join(a.out_dir, 'voice.wav'), wav, sr)
    cues[-1][1] = round(len(wav) / sr, 3)
    json.dump(cues, open(os.path.join(a.out_dir, 'cues.json'), 'w'), indent=1)
    json.dump({'voice': a.voice, 'speed': a.speed, 'lines': len(cues), 'duration': round(len(wav) / sr, 2)}, open(os.path.join(a.out_dir, 'voice_meta.json'), 'w'))
    print(f'voice.wav {len(wav)/sr:.1f}s, {len(cues)} cues, voice={a.voice}')

if __name__ == '__main__':
    main()
