"""clothed: shorts' rear-top outline moved onto the bare buttock contour (shorts follow the butt; ghost of the
bare contour above the shorts removed). bare: olive ghost line inside the upper buttock removed, pale texture smoothed."""
from common import *
from tools15 import *
from lib import _g1d
b=load('w/m10_b.png'); c=load('w/m11_c.png')
Lb=lum(b); Lc=lum(c)
def runs(L,y,x0=925,x1=1040,thr=90):
    row=L[y,x0:x1]; d=np.where(row<thr)[0]; out=[]
    for i in d:
        if out and i==out[-1][-1]+1: out[-1].append(i)
        else: out.append([i])
    res=[]
    for r in out:
        xs=np.array(r)+x0; w=255-row[np.array(r)]
        res.append((float((xs*w).sum()/w.sum()),len(r),int(row[np.array(r)].min())))
    return res
Y=np.arange(1000,1086)
bc=np.array([runs(Lb,y)[-1][0] for y in Y])
cc=[]
for y in Y:
    r=[q for q in runs(Lc,y) if q[2]<40 and q[1]>=2 and q[0]>bc[y-1000]-9]
    cc.append(r[-1][0] if r else np.nan)
cc=np.array(cc); ok=~np.isnan(cc); cc=np.interp(Y,Y[ok],cc[ok])
s=_g1d(bc-cc,2.0)
s=np.where(Y<1006,s*np.clip((Y-1000)/6,0,1),s)
s=np.clip(s,0,None)*np.clip((1084-Y)/8,0,1)
print(np.round(s[::4],1))
from contour import redraw_contour
pts=[(float(bc[k]),float(Y[k])) for k in range(4,len(Y),6)]
print('pts',np.round(pts,1).tolist())
c2=redraw_contour(c,pts,1.95,inside_pt=(960,1070),ref_frac=(0.72,0.98),rmax=10.0,taper=(5,4))
save(c2,'w/m12_c.png')
# ---- bare: ghost line inside the upper buttock + blocky pale texture ----
G=[(931.5,1003.5),(936,1008),(941,1013.5),(946,1019),(951,1024.5),(956,1030),(961,1035.5)]
Dg,Tg,_,_=poly_dist(G,(920,995,975,1045))
E=(Dg<2.6)&(Tg>0.0)&(Tg<1.0)&(Lb>150)
V=dil(E,3)&~E&(Lb>150)
b2=harmonic_fill(b,E,V,iters=600)
# smooth the pale cheek area (masked Gaussian), keeping ink, rim band, tan line and the arm crisp
from m7_shadow import smooth_patch
pale=(b2[...,0]-b2[...,1]<45)&(lum(b2)>175)
reg=box(938,1008,1004,1120)&ero(pale,3)
L2=lum(b2)
m=reg.astype(np.float32)
num=cv2.GaussianBlur(b2*m[...,None],(0,0),2.2); den=cv2.GaussianBlur(m,(0,0),2.2)
sm=num/np.maximum(den[...,None],1e-3)
w=cv2.GaussianBlur(m,(0,0),1.5)*m
b2=b2*(1-w[...,None])+sm*w[...,None]
save(b2,'w/m12_b.png')
