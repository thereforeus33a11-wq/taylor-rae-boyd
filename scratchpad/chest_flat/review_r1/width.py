import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def L(p): return np.asarray(Image.open(p).convert('L')).astype(int)
# dark tee pixels (<60) per row: find the contiguous dark run containing the center x
def run(Lm,y,cx):
    dark=Lm[y]<70
    if not dark[cx]: 
        # search near
        for d in range(1,30):
            if dark[cx+d]: cx=cx+d;break
            if dark[cx-d]: cx=cx-d;break
    l=cx
    while l>0 and (dark[l-1] or dark[max(l-3,0):l].any()): l-=1
    r=cx
    while r<len(dark)-1 and (dark[r+1] or dark[r+1:r+4].any()): r+=1
    return l,r
for v,cx in [('front',843),('back',830)]:
    a=L(f'{S}/venice_help/turnaround/final/clothed_{v}.png'); b=L(f'{S}/chest_flat/final/clothed_{v}.png')
    print(v)
    for y in range(640,860,20):
        la,ra=run(a,y,cx); lb,rb=run(b,y,cx)
        print(f'  y{y}: orig {la}-{ra} ({ra-la})  new {lb}-{rb} ({rb-lb})')
