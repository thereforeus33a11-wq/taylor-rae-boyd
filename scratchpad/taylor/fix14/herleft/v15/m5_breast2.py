"""master bare breast v2: HR shading (no disc), HR pigment removed, new contour with the nipple at the apex
(y~575, tip ~665), soft areola cap and slightly darker nipple in the front view's tones."""
from common import *
from contour import *
from m2_regions import soft_rect, paste
from breast_geo2 import *
import garm14 as gm
b=load('w/m4_b.png')
HRb=loadm(HRD+'bare_clean_v14a.png')
# 1) HR's bare breast shading (no highlight disc)
w=soft_rect(630,500,775,650,8)
w=np.where((xx<700)&(yy>=508)&(yy<646),np.clip((646-yy)/4,0,1)*np.clip((yy-500)/8,0,1),w)
b1=paste(b,HRb,w)
# 2) remove HR's areola/nipple pigment inside the body: chroma mask -> harmonic fill
R,G=b1[...,0],b1[...,1]
ch=(R-G)/np.maximum(R,1)
L=lum(b1)
SXo=np.interp(yy,[553,560,566,571,578,585,592,600],[690,684,676,671,669,668,667,667])
region=box(660,550,712,600)
pig=region&(ch>0.205)&(L>90)&(xx>SXo-3)
pig=dil(pig,3)&region&(xx>SXo-6)
valid=region&~pig&(ch<0.2)&(L>150)&(xx>SXo+4)
b1=harmonic_fill(b1,pig,valid|(~region&dil(region,2)),iters=1500)
print('pigment px',pig.sum())
save(b1,'w/m5a2_b.png')
# 3) contour
P,u,_=nipple_curve(height=3.6,half=5.0,expo=0.7,puff=1.0)
pts=[tuple(p) for p in P[::8]]
Pd,tt=dense(pts); Ltot=tt[-1]
itip=np.argmin(np.abs(u)) ; tipxy=P[itip]
jt=np.argmin(np.hypot(Pd[:,0]-tipxy[0],Pd[:,1]-tipxy[1])); tn=tt[jt]/Ltot
print('tip',tipxy,'tn',tn)
hwf=lambda t: 1.45-0.30*np.exp(-((t-tn)*Ltot/5.0)**2)
b2,mk=redraw_contour(b1,pts,hwf,inside_pt=(700,600),ref_frac=(0.02,0.12),rmax=7.0,taper=(4,0),return_masks=True,rim=False)
# clear the old outline left of the new one (background side, 6..16 px out)
Dd=mk['D']; Ii=mk['I']; n=len(dense(pts)[0])
far=(Dd>5.5)&(Dd<16)&(Ii>3)&(Ii<n-1)
farw=np.clip((Dd-5.5)/1.0,0,1)*far
yb,xb=np.where(far)
print('far px',far.sum())
x0=int(min(p[0] for p in pts)-7-8); y0=int(min(p[1] for p in pts)-7-8)
BG=np.array([201,201,202],np.float32)
full=farw.astype(np.float32)
b2=b2*(1-full[...,None])+BG*full[...,None]
save(b2,'w/m5b2_b.png')
np.save('w/breast_pts2.npy',np.array(pts))
# 4) areola cap and nipple tint (KD-tree distance to the dense new centreline; sign from the body polygon)
from scipy.spatial import cKDTree
Pf,uf,_=nipple_curve(height=3.6,half=5.0,expo=0.7,puff=1.0)
X0,Y0,X1,Y1=640,540,710,615
gy,gx=np.mgrid[Y0:Y1,X0:X1].astype(np.float64)
q=np.stack([gx.ravel()+0.0,gy.ravel()+0.0],1)
tree=cKDTree(Pf); dist,idx=tree.query(q)
poly_body=np.concatenate([Pf,[[760,642],[760,537]]],0)
pm=np.zeros((Y1-Y0,X1-X0),np.uint8); cv2.fillPoly(pm,[np.round((poly_body-[X0,Y0])*16).astype(np.int32)],1,shift=4)
ins=pm.ravel().astype(bool)
Dl=np.where(ins,-dist,dist).reshape(gy.shape); Ul=uf[idx].reshape(gy.shape)
depth=-Dl-1.3
AH=11.0
cap=5.5*np.sqrt(np.clip(1-(Ul/AH)**2,0,1))
g=np.clip((AH+0.7-np.abs(Ul))/1.6,0,1); g=g*g*(3-2*g)
h=np.clip((cap+1.0-depth)/2.0,0,1); h=h*h*(3-2*h)
inside=(Dl<-0.4)
wa=(g*h*inside).astype(np.float32)
SX=surf_x(gy)
bumpm=inside&(gx<SX+0.3)&(np.abs(Ul)<6.0)
wn=cv2.GaussianBlur(bumpm.astype(np.float32),(0,0),0.6)*inside
AREOLA=np.array([0.915,0.75,0.745],np.float32); NIP=np.array([0.83,0.58,0.58],np.float32)
mult=1-wa[...,None]*(1-AREOLA)
mult=mult*(1-wn[...,None]*(1-NIP/AREOLA))
b3=b2.copy()
b3[Y0:Y1,X0:X1]=b2[Y0:Y1,X0:X1]*mult
# ghost of the old outline at the lower end (left of the new line, above the notch)
Dd=mk['D']
gh=box(660,628,678,646)&(Dd>2.2)&(yy<643.5-0.0*xx)
b3[gh]=np.array([201,201,202],np.float32)
# HL's inframammary fold line (reaches the notch and tapers) instead of HR's blunt one
a4=load('w/m4_b.png')
La=lum(a4)
fx=np.arange(679,750); fy=np.array([679+0.0]*0,float)
fy=np.array([np.argmin(La[634:656,x])+634 for x in fx],float)
from scipy.ndimage import median_filter
fy=median_filter(fy,5,mode='nearest')
FY=np.interp(xx,fx,fy)
wf=np.clip((4.5-np.abs(yy-FY))/1.5,0,1)*box(679,630,752,656)*np.clip((750-xx)/6,0,1)*np.clip((xx-678.5)/1.0,0,1)
b3=b3*(1-wf[...,None])+a4*wf[...,None]
save(b3,'w/m5c2_b.png')
