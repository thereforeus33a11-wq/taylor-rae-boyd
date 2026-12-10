# s9o: front-leg rim band, inner edge (rows 1240-2175, both images). The edge between skin and rim had a sawtooth:
# at every column step the pixel beside the ramping edge pixel also carried part of the old (wider) rim for ~4
# rows, so the edge read jagged at 3x. The edge is re-rendered: its sub-pixel position is measured per row (where
# saturation crosses half-way between skin and rim), smoothed along the leg (sigma 4 rows), and the 3-4 pixels
# around it are redrawn as skin / rim mixed by true coverage. Skin further in, the rim band and the outline are kept.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
G=np.load('w/s6a_geom.npy'); ys=G[:,0].astype(int); xn=G[:,1]
def run(I):
    L=lum(I); S=sat(I); O=I.copy()
    rows=[]; bs=[]; xls=[]
    for i,y in enumerate(ys):
        if y<1240 or y>2175: continue
        x=int(round(xn[i]))+3
        while L[y,x]>=150 and x>xn[i]-8: x-=1          # onto the line
        while L[y,x]<150: x-=1                           # leave the line: x = first non-line pixel (AA or rim)
        xl=x
        x=xl
        while x>xl-18 and S[y,x]<52: x-=1               # through the rim
        # S[y,x]>=52 (skin side), S[y,x+1]<52 (rim side): sub-pixel crossing at pixel-edge coords
        s0,s1=S[y,x],S[y,x+1]
        b=x+0.5+(s0-52)/max(s0-s1,1e-3)                  # boundary position in pixel-edge coordinates
        rows.append(y); bs.append(b); xls.append(xl)
    rows=np.array(rows); bs=np.array(bs); xls=np.array(xls)
    bsm=_g1d(bs,4.0)
    for y,b,xl in zip(rows,bsm,xls):
        fb=int(np.floor(b))
        skin=np.median(I[y,fb-7:fb-3],0)
        rr=I[y,fb+2:xl] if xl-(fb+2)>=1 else I[y,fb+1:fb+2]
        rim=np.median(rr,0)
        for x in range(fb-3,min(fb+2,xl)):
            cov=np.clip(x+1-b,0,1)                       # rim share of pixel [x,x+1)
            O[y,x]=cov*rim+(1-cov)*skin
    return O,np.abs(bsm-bs).max()
for nm in 'CB':
    I=load('w/s9m_%s.png'%nm); O,dmax=run(I); save(O,'w/s9o_%s.png'%nm)
    print(nm,'max edge move %.2f'%dmax,'changed',(np.abs(O-I).max(-1)>3).sum())
