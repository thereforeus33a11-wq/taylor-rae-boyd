import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
from PIL import Image
from scipy.signal import argrelextrema
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
kind=sys.argv[1]
F=np.array(Image.open(f'{H}/{kind}_v16defs.png').convert('RGB')).astype(float)
L=0.299*F[...,0]+0.587*F[...,1]+0.114*F[...,2]
S=json.load(open(f'{H}/{kind}_strokes.json'))['items']
for it in S:
    if it['type']!='line': continue
    C,s=dl.curve_points(it,spacing=0.5)
    d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)
    N=np.stack([-d[:,1],d[:,0]],1)
    t=np.arange(-6,6.01,0.25)
    prof=dl.sample_lines(L,C,N,t)
    c0=len(t)//2
    hits=[]
    for i in range(len(C)):
        p=prof[i]
        core=p[c0-4:c0+5].min()
        # secondary minima at |t| in [1.75,4.5]
        for side in (-1,1):
            idx=[c0+side*k for k in range(7,19)]
            seg=p[idx]
            j=np.argmin(seg); m=seg[j]
            # must be a local min with a hump between it and core
            between=p[min(c0,idx[j]):max(c0,idx[j])+1]
            hump=between.max()
            outer=p[idx[min(j+2,len(idx)-1)]] if True else None
            if hump-m>8 and outer-m>6 and 0<j<len(idx)-1:
                hits.append((round(float(s[i]),1),side,round(float(t[idx[j]]),2),round(float(hump-m),1),C[i].round(1).tolist()))
    # hook: turning angle of the last/first 6 px vs the preceding 6 px
    def ang(a,b):
        return np.degrees(np.arccos(np.clip(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
    n=len(C); k=12
    hs=ang(C[k]-C[0],C[2*k]-C[k]) if n>2*k else np.nan
    he=ang(C[-1]-C[-1-k],C[-1-k]-C[-1-2*k]) if n>2*k else np.nan
    runs=[]
    if hits:
        cur=[hits[0]]
        for h in hits[1:]:
            if h[0]-cur[-1][0]<=1.0 and h[1]==cur[-1][1]: cur.append(h)
            else: runs.append(cur); cur=[h]
        runs.append(cur)
    runs=[r for r in runs if r[-1][0]-r[0][0]>=2.0]
    print(f"{it['name']:24s} hook start {hs:5.1f} deg end {he:5.1f} deg | parallel-line runs >=2px: {len(runs)}")
    for r in runs:
        print('     run s %.1f-%.1f side %+d offset %.2f px, hump %.1f, at %s..%s'%(r[0][0],r[-1][0],r[0][1],np.median([h[2] for h in r]),max(h[3] for h in r),r[0][4],r[-1][4]))
