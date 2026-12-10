# s9w: (found in the 3x sweep) near-leg front contour, rows 1240-2178, both images. Between the skin and the
# rebuilt rim band (s8c) each row has a 2-4 px run of one flat colour (the row's skin median used to fill old rim
# remnants). That median jumps from row to row (up to 8-20 L at the knee, y 1652-1674, and above the ankle,
# y 2014-2018), so the rim's inner edge reads as a ladder of short horizontal dashes. Each run is replaced by the
# skin colour right beside it, smoothed along the contour (Gaussian over rows, sigma 2), so the skin's shading
# runs on into the rim; the rim's inner anti-aliasing pixel keeps its coverage and is re-blended. Ink, the rim
# band itself and the skin beside the run are not touched.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
G=np.load('w/s6a_geom.npy'); ys=G[:,0].astype(int); xn=G[:,1]; wn=G[:,2]
def fix(I):
    O=I.copy(); L=lum(I); rec=[]
    for i,y in enumerate(ys):
        if y<1240: continue
        e=xn[i]-wn[i]/2; x=int(e)
        while L[y,x]<175: x-=1
        while L[y,x]>=175: x-=1
        aa=None
        same=lambda a,b: np.all(I[y,a]==I[y,b])
        if not same(x,x-1) and same(x-1,x-2): aa=x; x-=1     # the rim's inner AA pixel
        r0=x; v=I[y,x].copy()
        while np.all(I[y,r0-1]==v): r0-=1
        rec.append((y,r0,x,aa,v,I[y,r0-1].copy()))
    left=np.array([r[5] for r in rec],np.float32)
    lp=np.pad(left,((2,2),(0,0)),mode='edge')
    left=np.median(np.stack([lp[k:k+len(left)] for k in range(5)],0),0)              # no single-row outliers
    sm=np.stack([_g1d(left[:,k],2.0) for k in range(3)],1)
    n=0
    for j,(y,r0,x,aa,v,l) in enumerate(rec):
        if x-r0+1<2: continue
        u=sm[j]
        O[y,r0:x+1]=u; n+=x-r0+1
        if aa is not None:
            rim=I[y,aa+1]; Lv=lum(v[None])[0]; Lr=lum(rim[None])[0]; La=L[y,aa]
            a=np.clip((La-Lv)/max(Lr-Lv,1),0,1)
            O[y,aa]=u+a*(rim-u)
    return O,n
C=load('w/s9v_C.png'); B=load('w/s9v_B.png')
# above the ankle (rows 2015-2017) the rim band's first two pixels are dark grey (a jog in the rebuilt rim's
# inner edge): rebuilt by row interpolation between the clean rows 2014 and 2018 (x 816-823; the outline is kept)
for I in (C,B):
    for y in (2015,2016,2017):
        t=(y-2014)/4.0; I[y,816:824]=(1-t)*I[2014,816:824]+t*I[2018,816:824]
C2,nc=fix(C); B2,nb=fix(B); print('pixels',nc,nb)
save(C2,'w/s9w_C.png'); save(B2,'w/s9w_B.png')
# the wedge between the near-shin line and the far-leg line where they split (x 828, rows 2010-2016) was a linear
# ramp from ink up to a near-background grey (L 191) right at the split, a light tick between the two lines; it now
# ramps from ink to the far-leg strip colour of the row below (row 2017).
for I in (C2,B2):
    tgt=I[2017,828].copy()
    for y in range(2010,2017):
        t=(y-2009)/8.0; I[y,828]=(1-t)*np.array(INK,np.float32)+t*tgt
save(C2,'w/s9w_C.png'); save(B2,'w/s9w_B.png')
