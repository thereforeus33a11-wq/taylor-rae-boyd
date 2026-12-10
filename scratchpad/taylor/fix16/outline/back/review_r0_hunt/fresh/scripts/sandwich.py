import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1]
b=np.array(Image.open(f'{S}/fix16/outline/back/{kind}_v16outline.png').convert('RGB')).astype(float)
m=np.array(Image.open(f'{S}/fix16/outline/back/{kind}_outline_change_mask.png'))>0
H,W=m.shape
flag=np.zeros_like(m)
for ax in (0,1):
    for r in (1,2,3):
        for sgn in (1,):
            mp=np.roll(m,r,axis=ax); mn=np.roll(m,-r,axis=ax)
            cp=np.roll(b,r,axis=ax); cn=np.roll(b,-r,axis=ax)
            simil=np.abs(cp-cn).max(2)<14
            avg=(cp+cn)/2
            d=np.abs(b-avg).max(2)
            f=(~m)&mp&mn&simil&(d>14)
            # require the stripe gap fully unchanged between
            flag|=f
lab,n=ndi.label(ndi.binary_dilation(flag,iterations=2))
out=[]
for i,sl in enumerate(ndi.find_objects(lab)):
    f=flag[sl]&(lab[sl]==i+1)
    if f.sum()<2: continue
    ys,xs=np.nonzero(f); y0,x0=sl[0].start,sl[1].start
    out.append((int(f.sum()),[int(x0+xs.min()),int(y0+ys.min()),int(x0+xs.max()),int(y0+ys.max())]))
out.sort(key=lambda t:-t[0])
for o in out: print(o)
print(len(out))
