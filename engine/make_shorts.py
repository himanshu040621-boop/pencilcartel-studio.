#!/usr/bin/env python3
"""make_shorts.py — cut vertical 1080x1920 Shorts with burned-in captions from the finished video.
Usage: python3 -I make_shorts.py <video.mp4> <cues.json> <outdir> <spec.json>
spec.json: [{"name": "Short 1 - The Letter", "title": "$835 MORE\\NEVERY MONTH?!", "ranges": [[5,7],[163,172]], "footer": "Full video on Pencil Cartel"}]
ranges are inclusive cue-index ranges joined in order (keep each Short 30–60 s: hook line first, payoff last).
Captions use the channel's Permanent Marker font; spelled-out numbers are shown as digits."""
import json, os, re, subprocess, sys
VIDEO, CUES, OUT, SPEC = sys.argv[1:5]
c = json.load(open(CUES)); FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
W2N = {'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,'eighteen':18,'nineteen':19,'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
def years(t):  # "twenty twenty-six" -> 2026
    return re.sub(r'\b(nineteen|twenty) (ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(one|two|three|four|five|six|seven|eight|nine))?\b',
                  lambda m: str(W2N[m.group(1)] * 100 + W2N[m.group(2)] + (W2N[m.group(3)] if m.group(3) else 0)), t)
def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
def wrap(t, n=26):
    t = years(t); L = []; cur = ''
    for x in t.split():
        if len(cur) + len(x) + 1 > n and cur: L.append(cur); cur = x
        else: cur = (cur + ' ' + x).strip()
    L.append(cur); return '\\N'.join(L)
os.makedirs(OUT, exist_ok=True)
for sp in json.load(open(SPEC)):
    segs = [(c[a][0], c[b][1], a, b) for a, b in sp['ranges']]; ev = []; off = 0
    for s0, s1, a, b in segs:
        for i in range(a, b + 1):
            ev.append(f'Dialogue: 0,{ts(max(c[i][0],s0)-s0+off)},{ts(min(c[i][1],s1)-s0+off-0.02)},Cap,,0,0,0,,{wrap(c[i][2])}')
        off += s1 - s0
    ev.append(f'Dialogue: 1,{ts(0)},{ts(off)},Title,,0,0,0,,{sp["title"]}')
    ev.append(f'Dialogue: 1,{ts(0)},{ts(off)},Foot,,0,0,0,,{sp.get("footer","Full video on Pencil Cartel")}')
    ass = '[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n' \
          'Style: Title,Permanent Marker,104,&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,9,0,8,60,60,190,1\n' \
          'Style: Cap,Permanent Marker,70,&H0041D8F5,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,7,0,8,70,70,1290,1\n' \
          'Style: Foot,Patrick Hand,52,&H00C8C8C8,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,3,0,2,60,60,90,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(ev) + '\n'
    ap = os.path.join(OUT, sp['name'] + '.ass'); open(ap, 'w').write(ass)
    ins = []; fc = ''
    for k, (s0, s1, a, b) in enumerate(segs):
        ins += ['-ss', f'{s0:.2f}', '-to', f'{s1:.2f}', '-i', VIDEO]
        fc += f'[{k}:v]setpts=PTS-STARTPTS[v{k}];[{k}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={s1-s0-0.08:.2f}:d=0.08[a{k}];'
    n = len(segs); fc += ''.join(f'[v{k}][a{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=1[cv][ca];'
    fc += f"[cv]scale=1080:-2,pad=1080:1920:0:(1920-ih)/2-60:color=0x1E2433,subtitles='{ap}':fontsdir='{FONTS}'[ov]"
    out = os.path.join(OUT, sp['name'] + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[ov]', '-map', '[ca]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True, stdin=subprocess.DEVNULL)
    os.remove(ap); print(out, f'{off:.1f}s')
