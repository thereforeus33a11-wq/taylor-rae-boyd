"""clothed: below the crop-top hem the visible underboob/underbust must be the bare image's (new breast contour)."""
from common import *
c=load('w/m4_c.png'); b=load('w/m5c2_b.png')
L=lum(c); R,G=c[...,0],c[...,1]
xs=np.arange(656,740); yh=[]
for x in xs:
    red=[y for y in range(590,625) if R[y,x]-G[y,x]>80 and G[y,x]<120 and R[y,x]>90 and L[y,x]<120]
    # first contiguous red run from the top
    if not red: yh.append(np.nan); continue
    y=red[0]
    while y+1 in red: y+=1
    dark=[k for k in range(y,y+6) if L[k,x]<100]
    run=[]
    for k in dark:
        if not run or k==run[-1]+1: run.append(k)
        else: break
    yh.append(np.mean(run) if 1<=len(run)<=4 else np.nan)
yh=np.array(yh,float); ok=~np.isnan(yh)
yh=np.interp(xs,xs[ok],yh[ok])
from scipy.ndimage import median_filter
yh=median_filter(yh,5,mode='nearest')
print(np.round(yh[::4],1))
YH=np.full(W,np.nan); YH[xs]=yh
X0,X1,Y1=646,730,664
out=c.copy()
for x in range(X0,X1):
    if x<656:
        for y in range(616,Y1): out[y,x]=b[y,x]
        continue
    h=YH[x]
    Ls=lum(c[int(h+4):int(h+6),x].reshape(-1,1,3)).mean()
    for y in range(int(np.floor(h))-1,Y1):
        dy=y-h
        if dy<=0.5: continue
        if dy<=2.5:
            a=np.clip((Ls-L[y,x])/(Ls-20),0,1)
            out[y,x]=b[y,x]*(1-a)+np.array(INK,np.float32)*a
        else:
            out[y,x]=b[y,x]
# columns >=700: only where the clothed and bare already agree; blend the right edge over 8 px
wr=np.clip((X1-xx)/8,0,1)
reg=box(X0,590,X1,Y1)
out=np.where(reg[...,None],c*(1-wr[...,None])+out*wr[...,None],c)
save(out,'w/m6_c.png')
# --- clean hem underside outline at the front corner (crisp stroke; below it the bare image) ---
from contour import dense
import garm14 as gm
c6=out
pts=[(655.0,604.0),(655.1,609.0),(655.6,612.2),(657.2,613.5),(659.5,612.8),(662.5,611.5),(666.0,610.1),(670.0,608.7),
     (674.0,608.0),(680.0,608.2),(688.0,609.6),(696.0,611.3),(704.0,613.2),(712.0,615.4)]
P,tt=dense(pts)
D,I=gm.signed_dist(P[:,0],P[:,1],(640,596,720,630))
if D[600,680]>0: D=-D          # trim side negative
n=len(P)
inb=(I>0)&(I<n-1)
zone=box(648,598,716,640)
below=(D>0)&zone
o=c6.copy()
# below the line (and the area left/below the corner): bare
o[below&inb]=b[below&inb]
left=zone&(xx<655)&(yy>613)
o[left]=b[left]
a=np.clip(1.45+0.5-np.abs(D),0,1)*inb*zone
o=o*(1-a[...,None])+np.array(INK,np.float32)*a[...,None]
# fade into the existing (good) line for x>700
wt=np.clip((712-xx)/10,0,1)*zone
o=c6*(1-wt[...,None])+o*wt[...,None]
save(o,'w/m6_c.png')
