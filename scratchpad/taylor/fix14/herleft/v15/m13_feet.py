"""bare near-foot toe underside = the clothed toe outline on the footbed line (smooth, even weight), background below"""
from common import *
from contour import redraw_contour
from lib import _g1d
b=load('w/m12_b.png'); c=load('w/m12_c.png')
R,G,B=c[...,0],c[...,1],c[...,2]; L=lum(c)
pur=(R-G>25)&(B-G>8)&(L<120)
xs=np.arange(661,770)
yb=np.array([2340+np.where(pur[2340:2400,x])[0][0] for x in xs],float)
yb_s=_g1d(yb,1.5)
BG=np.array([201,201,202],np.float32)
b2=b.copy()
for k,x in enumerate(xs):
    y0=int(np.floor(yb_s[k]))
    if x<=772:
        # bottom part of the toes from the clothed (same toes), background below the footbed line
        b2[y0-7:y0,x]=c[y0-7:y0,x]
        b2[y0:2396,x]=BG
# blend the copy's top edge (7 px above the line) and the right end into the bare
pts=[(661.5,2350.5),(663.0,2353.0)]+[(float(x),float(yb_s[k]-1.7)) for k,x in enumerate(xs) if (x-663)%6==0 and x>663]+[(778.0,2377.7),(786.0,2377.5)]
print(np.round(pts,1).tolist())
b3=redraw_contour(b2,pts,1.45,inside_pt=(720,2362),ref_frac=(0.3,0.6),rmax=3.5,taper=(3,6),rim=False)
# soft seam: the copied band's top edge
w=np.zeros((H,W),np.float32)
for k,x in enumerate(xs):
    y0=yb_s[k]
    col=np.clip((yy[:,x]-(y0-8))/2.5,0,1)*(yy[:,x]<y0+20)
    w[:,x]=col
w[:, 765:770]*=np.linspace(1,0.3,5)[None,:]
out=b*(1-w[...,None])+b3*w[...,None]
# right end beyond the copy: keep bare's own sole line
save(out,'w/m13_b.png')
# ---- clothed: near footbed's top outline (smooth the flat-topped stepped hump) ----
from tools15 import redraw_line
c=load('w/m12_c.png'); Lc=lum(c)
fx=np.arange(852,930)
fy=[]
for x in fx:
    col=Lc[2352:2376,x]; i=np.where(col<75)[0]
    fy.append(2352+i[0] if len(i) else np.nan)
fy=np.array(fy,float); ok=~np.isnan(fy); fy=np.interp(fx,fx[ok],fy[ok])
fys=_g1d(fy,3.0)
print('footbed top',np.round(fys[::6],1))
pts=[(float(x),float(fys[k]+1.6)) for k,x in enumerate(fx) if k%6==0]
c2=redraw_line(c,pts,1.9,(880,2355),rmax=3.6,taper=(6,8))
save(c2,'w/m13_c.png')
