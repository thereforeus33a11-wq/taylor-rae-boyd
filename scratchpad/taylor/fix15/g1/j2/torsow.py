import numpy as np
from PIL import Image
from scipy import ndimage as ndi
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
for v,sole,cx in [('front',2401,800),('back',2406,830)]:
    for kind in ['bare']:
        a=np.asarray(Image.open(I+v+'/%s_v14clean.png'%kind).convert('RGB')).astype(int)
        m=np.abs(a-201).sum(2)>40
        m=ndi.binary_fill_holes(ndi.binary_opening(m,iterations=1))
        res=[]
        for y in range(400,1400,10):
            row=m[y]; xs=np.flatnonzero(np.diff(np.r_[0,row.astype(int),0]))
            runs=[(xs[i],xs[i+1]) for i in range(0,len(xs),2)]
            c=[r for r in runs if r[0]<=cx<r[1]]
            if c: res.append((y,sole-y,int(c[0][0]),int(c[0][1]),int(c[0][1]-c[0][0]),len(runs)))
        print(v,kind)
        for r in res: print('  ',r)
