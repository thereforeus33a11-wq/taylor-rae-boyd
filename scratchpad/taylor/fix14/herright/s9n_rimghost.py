# s9n: front-leg rim, inner side (rows 1240-2175, both images): a dotted line of desaturated skin pixels runs 1-3 px
# inside the rim band's inner edge (the old rim's light pixel, too dark for s8c's remnant test). Skin pixels within
# 5 px inside the rim edge whose saturation is >15 below the local skin (median of the next 5 px further in) are
# replaced by that local skin colour, only where the saturation dips (less saturated than the pixel nearer the rim),
# so the edge's own anti-aliasing ramp is kept. The rim band, its 1-px edge pixel and the outline are not touched.
import sys; sys.path.insert(0,'tools')
from lib14 import *
G=np.load('w/s6a_geom.npy'); ys=G[:,0].astype(int); xn=G[:,1]; wn=G[:,2]
def clean(I):
    O=I.copy(); L=lum(I); S=sat(I); n=0; rows=[]
    for i,y in enumerate(ys):
        if y<1240 or y>2175: continue
        e=int(np.floor(xn[i]-wn[i]/2))
        # rim inner edge: walk left from the line through rim pixels (low sat, light)
        x=e
        while x>e-16 and not (S[y,x]<30 and L[y,x]>165): x-=1
        while x>e-16 and (S[y,x]<30 and L[y,x]>165): x-=1
        xb=x                                   # the edge (mixed) pixel
        ref=I[y,xb-10:xb-5]; Sk=np.median(sat(ref)); col=np.median(ref,0)
        for xx in range(xb-5,xb):
            if S[y,xx]<Sk-15 and S[y,xx]<S[y,xx+1]-8:      # a dip, not the edge's monotone AA ramp
                O[y,xx]=col; n+=1; rows.append(y)
    return O,n,rows
for nm in 'CB':
    I=load('w/s9m_%s.png'%nm); O,n,rows=clean(I); save(O,'w/s9n_%s.png'%nm)
    print(nm,'px',n,'rows',sorted(set([r//20*20 for r in rows])))
