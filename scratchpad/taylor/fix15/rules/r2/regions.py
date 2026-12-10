"""rev 2: herright own regions = where herright clean differs from mirrored herleft clean; plus final-vs-clean check."""
import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
I=S+'/fix15/inputs'
ld=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(int)
for kind in ('clothed','bare'):
    hl=ld(f'{I}/herleft/{kind}_v14clean.png'); hr=ld(f'{I}/herright/{kind}_v14clean.png')
    d=np.abs(hr-hl[:,::-1]).max(2)>8
    d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    print(kind,'herright vs mirror(herleft): changed px',int(d.sum()))
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a>40: print(f'  region x {x}-{x+w-1} y {y}-{y+h-1} area {a}')
for v in ('herleft','herright'):
    for kind in ('clothed','bare'):
        f=ld(f'{S}/fix14/{v}/{kind}_v14.png'); c=ld(f'{I}/{v}/{kind}_v14clean.png')
        dd=np.abs(f-c).max(2); m=dd>0
        ys,xs=np.nonzero(m)
        darker=(f.sum(2)<=c.sum(2))[m].mean() if m.any() else 0
        print(v,kind,'final vs clean: changed',int(m.sum()),'bbox',(xs.min(),ys.min(),xs.max(),ys.max()) if m.any() else None,'darker share %.3f'%darker)
