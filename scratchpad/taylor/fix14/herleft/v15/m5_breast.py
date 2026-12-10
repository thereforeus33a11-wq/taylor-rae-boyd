from common import *
from contour import *
from m2_regions import soft_rect, paste
from breast_geo import *
b=load('w/m4_b.png')
HRb=loadm(HRD+'bare_clean_v14a.png')
# 1) HR's bare breast shading (no highlight disc), soft seam inside the pale chest
w=soft_rect(630,500,775,650,8)
w=np.where((xx<700)&(yy>=508)&(yy<646),np.clip((646-yy)/4,0,1)*np.clip((yy-500)/8,0,1),w)
b1=paste(b,HRb,w)
# 2) wipe HR's old nipple/areola (colour and outline) inside the body: harmonic skin
A=(poly([(662,553),(690,553),(690,592),(662,592)])>0.5)
inner=A&(xx>=np.interp(yy,[553,560,566,571,578,585,592],[690,684,678,674,672,671,671]))
ref=np.stack([np.median(b1[y,686:695],0) for y in range(H)])
ref=cv2.GaussianBlur(ref.reshape(H,1,3),(0,0),sigmaX=0.1,sigmaY=2.0).reshape(H,3)
fillimg=np.broadcast_to(ref[:,None,:],b1.shape)
wf=cv2.GaussianBlur(inner.astype(np.float32),(0,0),1.5)*(inner|dil(inner,3))
b1=b1*(1-wf[...,None])+fillimg*wf[...,None]
# outside the old/new contour, left of it: background repaint happens in the contour redraw
P,u,_=nipple_curve()
pts=[tuple(p) for p in P[::10]]
hwf=lambda t: 1.45
b2=redraw_contour(b1,pts,hwf,inside_pt=(700,600),ref_frac=(0.02,0.14),rmax=7.0,taper=(4,4))
save(b2,'w/m5b_b.png')
np.save('w/breast_pts.npy',np.array(pts))
# 3) areola cap and nipple colour
P,u,(sx,sy,nx,ny)=nipple_curve()
Pd=P[::4]; ud=u[::4]
D,I=gm.signed_dist(Pd[:,0],Pd[:,1],(650,540,700,600))
if D[580,690]>0: D=-D
U=np.where(I>=0,ud[np.clip(I,0,len(ud)-1)],99)
depth=-D-1.45
g=np.clip((11.5-np.abs(U))/3.5,0,1); g=g*g*(3-2*g)
h=np.clip((6.5-depth)/3.5,0,1); h=h*h*(3-2*h)
inside=(D<-0.6)
wa=g*h*inside
# nipple: inside the bump (outside the plain surface curve)
from breast_geo import surf_x
SX=surf_x(yy.astype(np.float64))
bumpm=inside&(xx+0.5<SX+0.8)&(np.abs(U)<5.5)&(yy>560)&(yy<582)
wn=cv2.GaussianBlur(bumpm.astype(np.float32),(0,0),0.6)*inside
AREOLA=np.array([0.945,0.83,0.83],np.float32); NIP=np.array([0.88,0.72,0.72],np.float32)
mult=1-wa[...,None]*(1-AREOLA)
mult=mult*(1-wn[...,None]*(1-NIP/AREOLA))
b3=b2.copy()
reg=box(650,540,700,600)
b3[reg]=(b2*mult)[reg]
save(b3,'w/m5c_b.png')
