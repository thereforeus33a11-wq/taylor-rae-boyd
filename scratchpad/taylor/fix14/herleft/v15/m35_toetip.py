"""master step 35 (bare): big-toe tip outline had a 2 px jog / notch where the m13 sole line met the original tip
(x 661-665, y 2350-2353); redraw the tip as one smooth stroke at the toe-outline weight"""
from common import *
from tools15 import draw_stroke
from contour import dense
from scipy.spatial import cKDTree
b=load('w/m30_b.png').astype(np.float32)
P=[(674,2339.7),(669,2340.1),(666,2341.3),(664.4,2343.4),(664.0,2346),(664.0,2349),(664.3,2352),(665.3,2355),(667.0,2357.8),(669.5,2360.2),(672.5,2362.3),(676,2364.5),(679,2366.3)]
Pd,tt=dense(P,0.25)
x0,y0,x1,y1=652,2330,686,2374
gy,gx=np.mgrid[y0:y1,x0:x1]
d,i=cKDTree(Pd).query(np.stack([gx.ravel(),gy.ravel()],1)); d=d.reshape(gy.shape); i=i.reshape(gy.shape)
tx=np.gradient(Pd[:,0]); ty=np.gradient(Pd[:,1]); n=np.hypot(tx,ty); nx,ny=ty/n,-tx/n
side=(gx-Pd[i,0])*nx[i]+(gy-Pd[i,1])*ny[i]
if side[-1,0]<0: side=-side          # bottom-left corner is background
t=tt[i]/tt[-1]
L=lum(b)
sub=b[y0:y1,x0:x1]
outz=(side>0.3)&(d<4.5)&(t>0.04)&(t<0.96)
sub[outz]=np.array([201,201,201],np.float32)
b[y0:y1,x0:x1]=sub
# inside: leftovers of the old jogged line just inside the new stroke (below the nail only)
reg=np.zeros(L.shape,bool); val=np.zeros(L.shape,bool)
ins=(side<-0.3)&(gy>=2347)&(t>0.04)&(t<0.96)
reg[y0:y1,x0:x1]=ins&(d>=1.3)&(d<3.6)
val[y0:y1,x0:x1]=ins&(d>=3.6)&(d<7)
Lb=lum(b); reg&=Lb<150; val&=Lb>=150
b=harmonic_fill(b,reg,val,iters=300)
al=lambda t_: float(np.clip(min(t_/0.08,(1-t_)/0.08),0,1))
out=draw_stroke(b,P,lambda t:1.65,lambda t:INK,al)
save(out,'w/m35_b.png')
