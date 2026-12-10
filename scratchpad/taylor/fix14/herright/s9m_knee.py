# s9m: near-leg front contour below the knee (y ~1745-1775): the redrawn line turned from -0.33 px/row to -0.1 px/row
# within ~6 rows, an angular kink. The line's measured centre (index coords, darkness-weighted) is smoothed along the
# leg (sigma 9 rows, max shift < 1 px) and the line redrawn there with reink 'shift' (rim and skin move with it).
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
import reink as RK
def centres(I,y0,y1):
    L=lum(I); out=[]
    for y in range(y0,y1):
        xs=np.arange(845,900); r=np.clip(100-L[y,845:900],0,None)
        # the outline is the rightmost dark run
        k=np.nonzero(r>0)[0]; k=k[k>=k.max()-6]
        out.append((xs[k]*r[k]).sum()/r[k].sum())
    return np.array(out)
for nm in 'CB':
    I=load('w/s9l_%s.png'%nm)
    yy=np.arange(1700,1820); cx=centres(I,1700,1820)
    sm=_g1d(cx,9.0)
    print(nm,'max shift %.2f at y %d'%(np.abs(sm-cx).max(),yy[np.argmax(np.abs(sm-cx))]))
    sel=(yy>=1722)&(yy<=1800)&((yy-1722)%4==0)
    ctrl=[(float(sm[i]),float(yy[i])) for i in np.nonzero(sel)[0]]
    O=RK.reink(np.clip(I,0,255).astype(np.uint8),ctrl,R=6,thr=100,fixed_offset=0,csig=0,width=3.3,out='shift',K=5,endfade=8).astype(np.float32)
    print(nm,'changed px',(np.abs(O-I).max(-1)>2).sum())
    save(O,'w/s9m_%s.png'%nm)
