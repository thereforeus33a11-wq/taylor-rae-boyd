"""Torso zone: lower back, hips, buttocks, upper thighs from Qc; hair tips from A on top."""
from common import *
import sys
Apath=sys.argv[1] if len(sys.argv)>1 else 'A1.png'
A=load(Apath); Q=load('Qc.png')
ZT=poly([(630,826),(1015,826),(1060,940),(1108,1040),(1112,1360),(548,1360),(552,1040),(600,940)])
# vertical feather on thighs: Q above 1290, A below 1350
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
wy=np.clip((1350-yy)/60.,0,1)
wy=wy*wy*(3-2*wy)
wz=feather(ZT,2.0)*wy
# hair overlay from A in the top area
R,G,B=A[...,0],A[...,1],A[...,2]; rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3); l=A.mean(2)
hairfill=(ratio<0.5)&(rb>15)&(l>100)
hairfill|=(l>215)&(np.abs(R-G)<30)&(rb<60)  # white highlights
top=(yy<930)
hairfill&=top
# connect to big hair components only
n,lab,st,_=cv2.connectedComponentsWithStats(hairfill.astype(np.uint8),connectivity=8)
keep=np.zeros(n,bool); keep[1:]=st[1:,4]>60
hairfill=keep[lab]
ink=(l<110)&top
hairreg=hairfill|(ink&(cv2.dilate(hairfill.astype(np.uint8),np.ones((9,9),np.uint8))>0))
hairreg=cv2.morphologyEx(hairreg.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0
# AA ring around hair region: alpha from darkness relative to Q underneath
ring=(cv2.dilate(hairreg.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~hairreg
lq=Q.mean(2)
a_ring=np.clip((lq-l)/(lq-30+1e-3),0,1)*ring
ahair=hairreg.astype(np.float32)+a_ring
# Q pixels that are hair/ink where A is not hair: inpaint from Q skin
Rq,Gq,Bq=Q[...,0],Q[...,1],Q[...,2]; rq=Rq-Bq; ratq=(Rq-Gq)/(np.abs(rq)+1e-3)
qhair=((ratq<0.5)&(rq>15)&(lq>100))|(lq<110)
bad=qhair&top&(ZT)&~(cv2.dilate(hairreg.astype(np.uint8),np.ones((5,5),np.uint8))>0)
# exclude Q's own body outline (flanks): only interior of torso (A skin region)
skA=(ratio>0.55)&(rb>40)
bad&=cv2.dilate(skA.astype(np.uint8),np.ones((3,3),np.uint8))>0
bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8))>0
Qf=Q.copy()
if bad.any():
    Q8=np.clip(Q,0,255).astype(np.uint8)
    Qf=cv2.inpaint(Q8,bad.astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)
print('inpainted q-hair px',bad.sum())
T=Qf*(1-ahair[...,None])+A*ahair[...,None]
out=A*(1-wz[...,None])+T*wz[...,None]
save(out,'body_T.png')
np.save('wz.npy',wz.astype(np.float16)); np.save('ahair.npy',ahair.astype(np.float16))
Image.fromarray((hairreg*255).astype(np.uint8)).save('hairreg.png')
