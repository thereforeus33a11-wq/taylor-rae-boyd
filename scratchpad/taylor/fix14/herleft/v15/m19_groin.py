"""de-grain the soft shadow beside the groin crease (bare only); ink fold and tan line kept"""
from common import *
im=load('w/m18_b.png'); L=lum(im)
RB=im[...,0].astype(float)-im[...,2]
x0,y0,x1,y1=708,1014,762,1104
reg=box(x0,y0,x1,y1)
tan=dil(RB>82,3); ink=dil(L<160,2)
m=(reg&~tan&~ink).astype(np.float32)
sig=2.4
num=cv2.GaussianBlur(im*m[...,None],(0,0),sig); den=cv2.GaussianBlur(m,(0,0),sig)
sm=num/np.maximum(den[...,None],1e-3)
w=cv2.GaussianBlur(m,(0,0),1.0)*m
f=4
w*=np.clip(np.minimum(xx-x0,x1-xx)/f,0,1)*np.clip(np.minimum(yy-y0,y1-yy)/f,0,1)
out=im*(1-w[...,None])+sm*w[...,None]
save(out,'w/m19_b.png')
