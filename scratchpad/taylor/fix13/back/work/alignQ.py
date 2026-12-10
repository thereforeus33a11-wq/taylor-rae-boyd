"""Contour (SDF) flow: align Qc silhouette to A2 silhouette outside clothing and at the shoulders."""
from common import *
A=load('A2.png'); Q=load('Qc.png')
fa=~bgmask(A); fq=~bgmask(Q)
def sdf(m):
    i=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5); o=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)
    return i-o
sa=np.clip(sdf(fa),-16,16); sq=np.clip(sdf(fq),-16,16)
ia=np.clip(128+7*sa,0,255).astype(np.uint8); iq=np.clip(128+7*sq,0,255).astype(np.uint8)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
dis.setPatchSize(16); dis.setPatchStride(4)
fl=dis.calc(ia,iq,None)
al=clothes_alpha()
cl=cv2.dilate((al>0.05).astype(np.uint8),np.ones((15,15),np.uint8))>0
yy,xx=np.mgrid[0:H,0:W]
shoulder=((yy>420)&(yy<600))&((xx<720)|(xx>960))
w=((np.abs(sa)<10)&(~cl|shoulder)).astype(np.float32)
# never pull on hair contour (hair comes from A anyway): skip y<600 except shoulder zone
w[(yy<600)&~shoulder]=0
sig=10
num=np.stack([cv2.GaussianBlur(fl[...,i]*w,(0,0),sig) for i in range(2)],-1); den=cv2.GaussianBlur(w,(0,0),sig)[...,None]
f1=num/(den+1e-4)
num2=np.stack([cv2.GaussianBlur(fl[...,i]*w,(0,0),40) for i in range(2)],-1); den2=cv2.GaussianBlur(w,(0,0),40)[...,None]
f2=num2/(den2+1e-4)
a=np.clip(den/0.3,0,1); f=f1*a+f2*(1-a)
f*=np.clip(den2/0.02,0,1)
f=np.clip(f,-6,6)
print('flow mean abs',np.abs(f).mean(),'max',np.abs(f).max())
Qa=cv2.remap(Q,(xx+f[...,0]).astype(np.float32),(yy+f[...,1]).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
save(Qa,'Qa.png')
fqa=~bgmask(Qa)
print('mismatch outside clothes before',((fa^fq)&~cl).sum(),'after',((fa^fqa)&~cl).sum())
