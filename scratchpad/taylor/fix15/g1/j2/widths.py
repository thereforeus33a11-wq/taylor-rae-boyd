import numpy as np
from PIL import Image
from scipy import ndimage as ndi
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
def mask(v):
    a=np.asarray(Image.open(I+v+'/bare_v14clean.png').convert('RGB')).astype(int)
    bg=np.median(np.concatenate([a[5:40,5:40].reshape(-1,3),a[5:40,-40:-5].reshape(-1,3)]),0)
    d=np.abs(a-bg).sum(2)
    m=d>40
    m=ndi.binary_fill_holes(ndi.binary_opening(m,iterations=1))
    return a,m,bg
for v,sole in [('front',2401),('back',2406)]:
    a,m,bg=mask(v)
    print(v,'bg',bg,m.shape)
    out=[]
    for y in range(900,sole+1,10):
        row=m[y]
        # runs
        xs=np.flatnonzero(np.diff(np.r_[0,row.astype(int),0]))
        runs=[(xs[i],xs[i+1]) for i in range(0,len(xs),2)]
        runs=[r for r in runs if r[1]-r[0]>25]
        out.append((y,sole-y,[(int(s),int(e-s)) for s,e in runs]))
    np.save(v+'_mask.npy',m)
    for o in out: print(o)
