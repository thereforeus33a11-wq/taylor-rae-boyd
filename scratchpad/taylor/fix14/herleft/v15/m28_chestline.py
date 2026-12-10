"""bare upper-chest contour (x 746-782): an earlier neckline pass had nudged this piece of outline ~2 px up and
thinned it, leaving a small kink and a soft grey stretch; put it back on v14a's centreline at v14a's weight"""
from common import *
from tools15 import draw_stroke, refine_centerline, poly_dist
old=load('../w/pre_b.png').astype(np.float32)
b=load('w/m27_b.png').astype(np.float32)
P0=[(740,524.0),(746,521),(752,517.5),(758,514),(764,510.2),(770,506),(776,501.6),(782,496.5),(788,490.5)]
Q=refine_centerline(old,P0,search=2,sigma=3,thr=120)
Q=[tuple(q) for q in Q]
# clear the background side (above the line) of any ink left from the nudged line
from contour import dense
Pd,tt=dense(Q,0.25)
from scipy.spatial import cKDTree
x0,y0,x1,y1=736,484,792,532
gy,gx=np.mgrid[y0:y1,x0:x1]
d,i=cKDTree(Pd).query(np.stack([gx.ravel(),gy.ravel()],1)); d=d.reshape(gy.shape); i=i.reshape(gy.shape)
# side: above the line = background (normal points up-left)
tx=np.gradient(Pd[:,0]); ty=np.gradient(Pd[:,1]); n=np.hypot(tx,ty); nx,ny=ty/n,-tx/n
side=(gx-Pd[i,0])*nx[i]+(gy-Pd[i,1])*ny[i]
if side[0,0]<0: side=-side   # top-left corner is background
t=tt[i]/tt[-1]
zone=(side>0.3)&(d<4.5)&(t>0.05)&(t<0.95)&(gx>=748)&(gx<=784)
sub=b[y0:y1,x0:x1]
bgc=np.array([201,201,202],np.float32)
sub[zone]=bgc
b[y0:y1,x0:x1]=sub
al=lambda tt_: float(np.clip(min(tt_/0.12,(1-tt_)/0.12),0,1))
out=draw_stroke(b,Q,lambda t:1.55,lambda t:INK,al)
save(out,'w/m28_b.png')
