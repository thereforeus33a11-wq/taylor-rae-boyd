import sys; sys.path.insert(0,'code')
from z import *
from scipy import ndimage as nd
M=m2().astype(float); F=up2(fin()).astype(float)
x0,y0,x1,y1=np.load('work/ringmask_box.npy'); ring=np.load('work/ringmask.npy')
L=lambda a:a@[0.299,0.587,0.114]
LF=L(F[y0:y1,x0:x1]); LM=L(M[y0:y1,x0:x1])
H,W=ring.shape; yy,xx=np.mgrid[0:H,0:W]
# outer boundary fit excluding top
filled=nd.binary_fill_holes(ring)
edge=filled&~nd.binary_erosion(filled)
ey,ex=np.nonzero(edge)
cx0,cy0=1892-x0,2238-y0
ang=np.degrees(np.arctan2(ey-cy0,ex-cx0))  # -90 = up
sel=np.abs(ang+90)>55
A=np.c_[2*ex[sel],2*ey[sel],np.ones(sel.sum())]; b=ex[sel]**2+ey[sel]**2
c=np.linalg.lstsq(A,b,rcond=None)[0]; cx,cy=c[0],c[1]; R=np.sqrt(c[2]+cx**2+cy**2)
print('outer circle 2x',cx+x0,cy+y0,R, 'resid',np.abs(np.hypot(ex[sel]-cx,ey[sel]-cy)-R).mean())
# inner hole boundary: hole = filled&~ring, remove bead highlight comp: take largest comp
hole=filled&~ring; lab,n=nd.label(hole); sz=nd.sum(hole,lab,range(1,n+1)); hole=lab==(1+np.argmax(sz))
he=hole&~nd.binary_erosion(hole); hy,hx=np.nonzero(he)
A=np.c_[2*hx,2*hy,np.ones(len(hx))]; b=hx**2+hy**2
c=np.linalg.lstsq(A,b,rcond=None)[0]; icx,icy=c[0],c[1]; iR=np.sqrt(c[2]+icx**2+icy**2)
print('inner circle 2x',icx+x0,icy+y0,iR,'resid',np.abs(np.hypot(hx-icx,hy-icy)-iR).mean())
np.save('work/ringfit.npy',np.array([cx+x0,cy+y0,R,icx+x0,icy+y0,iR]))
din=nd.distance_transform_edt(~hole); dout=nd.distance_transform_edt(filled)
t=np.clip((din-0.5)/(din+dout-1),0,1)
th=np.degrees(np.arctan2(yy-cy,xx-cx))
bead=np.hypot(xx+x0-1891,yy+y0-2195.5)<20
use=ring&~bead
for s0 in range(-180,180,45):
  ss=use&(th>=s0)&(th<s0+45)
  pf=[LF[ss&(t>=a)&(t<a+0.1)].mean() for a in np.arange(0,1,0.1)]
  pm=[LM[ss&(t>=a)&(t<a+0.1)].mean() for a in np.arange(0,1,0.1)]
  print(s0,'F',' '.join('%5.0f'%v for v in pf)); print(s0,'M',' '.join('%5.0f'%v for v in pm))
