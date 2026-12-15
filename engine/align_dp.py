#!/usr/bin/env python3
"""align_dp.py — line timings for a voiceover the USER recorded (no transcription needed).
Usage: python3 -I align_dp.py voice.wav script.txt cues.json
Matches every script line to the pauses in the audio with dynamic programming; prints lines whose pace looks wrong."""
import json,re,subprocess,math,sys
voice,script,out=sys.argv[1:4]
lines=[l.strip() for l in open(script) if l.strip()]
tot=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',voice]))
p=subprocess.run(['ffmpeg','-hide_banner','-i',voice,'-af','silencedetect=noise=-35dB:d=0.12','-f','null','-'],stderr=subprocess.PIPE,text=True)
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',p.stderr)]
en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',p.stderr)]
pz=list(zip(st,en))
s0=pz[0][1] if pz and pz[0][0]<0.05 else 0.0
e0=pz[-1][0] if pz and pz[-1][1]>=tot-0.05 else tot
cands=[(a,b) for a,b in pz if a>s0+0.1 and b<e0-0.1]
M=len(cands);N=len(lines)
W=lambda t: len(re.sub(r'[^A-Za-z0-9]','',t))+3*len(re.findall(r'[.,?!…:]',t))
w=[W(l) for l in lines]
speech=(e0-s0)-sum(b-a for a,b in cands)
k=speech/sum(w)
# node j: boundary at pause j; line ends at cands[j][0], next starts cands[j][1]
starts=[s0]+[b for a,b in cands]; ends=[a for a,b in cands]+[e0]
INF=1e18
# cum weight for ideal pos
cw=[0]
for x in w: cw.append(cw[-1]+x)
idx_time=[(a+b)/2 for a,b in cands]
# position estimate for window
def ideal(i): return s0+(e0-s0)*cw[i+1]/cw[-1]
import bisect
win=60
dp=[dict() for _ in range(N)]
# line 0 starts at s0 (start index 0 in starts), ends at node j
def cost(i,sidx,eidx):
    # line i from starts[sidx] to ends[eidx]; inner pauses sidx..eidx-1 absorbed
    a=starts[sidx]; b=ends[eidx]
    inner=sum(cands[q][1]-cands[q][0] for q in range(sidx,eidx))
    d=max(0.05,(b-a)-inner); e=w[i]*k
    return 3*math.log(d/e)**2
def gap_bonus(j):
    L=cands[j][1]-cands[j][0]; return -0.8*min(L,0.9)
prev={0:(0.0,None)}  # key: start index into starts
back=[]
for i in range(N):
    cur={}
    c=bisect.bisect_left(idx_time,ideal(i))
    lo=max(0,c-win); hi=min(M,c+win)
    ends_range=list(range(lo,hi)) if i<N-1 else [M]
    for sidx,(pc,_) in prev.items():
        for j in ends_range:
            if j<sidx: continue
            if j-sidx>8: continue
            v=pc+cost(i,sidx,j)+(gap_bonus(j) if j<M else 0)
            ns=j+1
            if ns not in cur or v<cur[ns][0]: cur[ns]=(v,sidx)
    back.append(cur); prev=cur
# backtrack
key=M+1; segs=[]
for i in range(N-1,-1,-1):
    v,sidx=back[i][key]; segs.append((sidx,key-1)); key=sidx
segs.reverse()
cues=[]
for i,(sidx,j) in enumerate(segs):
    a=s0 if i==0 else (cands[sidx-1][0]+cands[sidx-1][1])/2
    b=e0 if j==M else (cands[j][0]+cands[j][1])/2
    cues.append([round(a,2),round(b,2),lines[i]])
json.dump(cues,open(out,'w'),indent=1)
r=[(b-a)/max(1,W(t)) for a,b,t in cues]
print(N,'lines',M,'pauses','k=%.3f'%k,'ratio min %.2f max %.2f'%(min(r)/k,max(r)/k))
for i,(a,b,t) in enumerate(cues):
    q=(b-a)/W(t)/k
    if q<0.6 or q>1.6: print(i,a,b,round(q,2),t[:60])
