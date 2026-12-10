import numpy as np
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/'
a=np.asarray(Image.open(B+'bare_v14.png').convert('RGB')).astype(float)
BG=np.array([203,202,202.])
L=a@[0.299,0.587,0.114]
def scan(y, x0, x1, direction):
    # direction +1: scanning from bg into figure going right (left contour); -1 going left
    xs=range(x0,x1,direction)
    row=a[y]; lr=L[y]
    seq=[(x,tuple(row[x].astype(int)),lr[x]) for x in xs]
    # find first non-bg
    i=0
    while i<len(seq) and np.abs(np.array(seq[i][1])-BG).sum()<10: i+=1
    if i>=len(seq): return None
    # dark run
    j=i
    cov=0
    while j<len(seq) and seq[j][2]<150:
        cov+= max(0,min(1,(185-seq[j][2])/(185-25)))
        j+=1
    core=min(s[2] for s in seq[i:j]) if j>i else None
    coreRGB=min(seq[i:j],key=lambda s:s[2])[1] if j>i else None
    # band run: bluish
    k=j
    while k<len(seq) and (seq[k][1][2]>seq[k][1][0]+5) : k+=1
    band=[s[1] for s in seq[j:k]]
    bw=k-j
    bandcol=tuple(np.median(np.array(band),0).astype(int)) if band else None
    return dict(edge=seq[i][0],ink_px=j-i,ink_cov=round(cov,2),core=coreRGB,band_w=bw,band=bandcol)
res={'L':[], 'R':[]}
for y in range(1320,2240,10):
    row=np.abs(a[y]-BG).sum(1)>10
    xs=np.nonzero(row)[0]
    # left leg outer left contour: first
    l=scan(y,xs.min()-2,xs.min()+40,1)
    r=scan(y,xs.max()+2,xs.max()-40,-1)
    res['L'].append(l); res['R'].append(r)
for side in 'LR':
    cov=[d['ink_cov'] for d in res[side] if d]
    px=[d['ink_px'] for d in res[side] if d]
    bw=[d['band_w'] for d in res[side] if d]
    cores=np.array([d['core'] for d in res[side] if d and d['core']])
    bands=np.array([d['band'] for d in res[side] if d and d['band']])
    print(side,'ink coverage width mean %.2f sd %.2f min %.2f max %.2f'%(np.mean(cov),np.std(cov),np.min(cov),np.max(cov)),'px',np.median(px),'band w med',np.median(bw),'p10',np.percentile(bw,10),'p90',np.percentile(bw,90))
    print('  core',np.median(cores,0),'band',np.median(bands,0))
