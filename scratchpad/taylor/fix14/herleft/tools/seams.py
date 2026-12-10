import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
def find(c, axis=0, minrun=18, k=2.2, minstep=1.6):
    """straight seams: rows (axis 0) or columns (axis 1) where the signed colour step between neighbours is
    consistent along a run of skin pixels and clearly larger than the steps one/two rows away"""
    a=c if axis==0 else c.transpose(1,0,2)
    sk=skinness(a)>0.5
    d=a[1:]-a[:-1]                       # step between row y and y+1
    sm=np.stack([cv2.blur(d[...,ch],(9,1)) for ch in range(3)],-1)   # 9-px running mean along the seam
    mag=np.linalg.norm(sm,axis=-1)
    ok=sk[1:]&sk[:-1]
    ok=ok&np.roll(ok,1,0)&np.roll(ok,-1,0)
    ref=np.maximum(np.roll(mag,2,0),np.roll(mag,-2,0))
    ref=np.maximum(ref,np.maximum(np.roll(mag,3,0),np.roll(mag,-3,0)))
    hit=ok&(mag>minstep)&(mag>k*ref)
    out=[]
    for y in range(4,hit.shape[0]-4):
        r=np.nonzero(hit[y])[0]
        if len(r)<minrun: continue
        runs=np.split(r,np.nonzero(np.diff(r)>3)[0]+1)
        for q in runs:
            if len(q)>=minrun: out.append((y,int(q[0]),int(q[-1]),round(float(mag[y,q].mean()),2)))
    return out
if __name__=='__main__':
    c=load(sys.argv[1])
    print('row seams (y between y and y+1, x0, x1, step)'); [print(' ',s) for s in find(c,0)]
    print('col seams (x, y0, y1, step)'); [print(' ',s) for s in find(c,1)]
