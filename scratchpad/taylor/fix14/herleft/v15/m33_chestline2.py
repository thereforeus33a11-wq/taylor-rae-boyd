"""master step 33: bare upper-chest contour x 700-746: the background side carried a 4-5 px grey ramp (a soft,
smudged upper edge, already in v14a); clear it to background and redraw the line crisp at the m28 weight"""
from common import *
from tools15 import draw_stroke, refine_centerline
from contour import dense
from scipy.spatial import cKDTree
b=load('w/m32_b.png').astype(np.float32)
P0=[(684,556.0),(692,549),(700,544),(708,539),(716,535.7),(724,532),(732,528),(740,524),(748,519.5),(756,515)]
Q=refine_centerline(b,P0,search=1.5,sigma=3,thr=120)
from scipy.ndimage import gaussian_filter1d
Qa=np.array(Q); Qs=Qa.copy(); Qs[:,1]=gaussian_filter1d(Qa[:,1],6,mode='nearest')
w=np.clip(np.minimum(np.arange(len(Qa)),len(Qa)-1-np.arange(len(Qa)))/8,0,1)
Qa[:,1]=Qa[:,1]*(1-w)+Qs[:,1]*w
Q=[tuple(q) for q in Qa]
Pd,tt=dense(Q,0.25)
x0,y0,x1,y1=680,505,762,565
gy,gx=np.mgrid[y0:y1,x0:x1]
d,i=cKDTree(Pd).query(np.stack([gx.ravel(),gy.ravel()],1)); d=d.reshape(gy.shape); i=i.reshape(gy.shape)
tx=np.gradient(Pd[:,0]); ty=np.gradient(Pd[:,1]); n=np.hypot(tx,ty); nx,ny=ty/n,-tx/n
side=(gx-Pd[i,0])*nx[i]+(gy-Pd[i,1])*ny[i]
if side[0,0]<0: side=-side
t=tt[i]/tt[-1]
zone=(side>0.3)&(d<6)&(gx>=698)&(gx<=748)
sub=b[y0:y1,x0:x1]; sub[zone]=np.array([201,201,201],np.float32); b[y0:y1,x0:x1]=sub
# skin side: remove leftovers of the old (kinked) line below the new stroke
Lb=lum(b)
reg=np.zeros(Lb.shape,bool); val=np.zeros(Lb.shape,bool)
sk=(side<-0.3)&(gx>=698)&(gx<=748)
reg[y0:y1,x0:x1]=sk&(d>=1.2)&(d<4.5)
val[y0:y1,x0:x1]=sk&(d>=4.5)&(d<9)
reg&=(Lb<200)
b=harmonic_fill(b,reg,val,iters=400)
# stroke over the whole segment; full weight from x 698 to 748 and fading into the existing line at both ends
def al(t_):
    return float(np.clip(min(t_/0.16,(1-t_)/0.16),0,1))
out=draw_stroke(b,Q,lambda t:1.55,lambda t:INK,al)
save(out,'w/m33_b.png')
