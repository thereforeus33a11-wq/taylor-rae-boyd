"""Outer de-halo + smooth background + inner ringing clamp along the silhouette.
usage: python dehalo.py in.png out.png [bgmask_out.png]"""
import sys, numpy as np, cv2
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
a=np.array(Image.open(src).convert('RGB')).astype(np.float32)
H,W=a.shape[:2]
lum=a.mean(2); sat=a.max(2)-a.min(2)
cand=((lum>150)&(sat<28)).astype(np.uint8)
n,lab=cv2.connectedComponents(cand,connectivity=4)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border))
# smooth background fit (quadratic) on far-bg pixels
far=cv2.distanceTransform(bg.astype(np.uint8),cv2.DIST_L2,5)>25
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
X=(xx/W-0.5); Y=(yy/H-0.5)
basis=[np.ones_like(X),X,Y,X*X,Y*Y,X*Y]
A=np.stack([b[far] for b in basis],1)
bgimg=np.zeros_like(a)
for c in range(3):
    coef,*_=np.linalg.lstsq(A,a[...,c][far],rcond=None)
    bgimg[...,c]=sum(k*b for k,b in zip(coef,basis))
out=a.copy()
ink=np.array([20,11,14],np.float32)
bl=bgimg.mean(2); il=ink.mean()
alpha=np.clip((bl-lum)/(bl-il),0,1)
# only near the figure use alpha; elsewhere pure bg
dfig=cv2.distanceTransform(bg.astype(np.uint8),cv2.DIST_L2,5)  # distance of bg pixel to figure
inkall=(lum<95)
dink=cv2.distanceTransform((~inkall).astype(np.uint8),cv2.DIST_L2,3)
alpha[(dfig>4)|(dink>1.6)]=0
o_bg=bgimg*(1-alpha[...,None])+ink*alpha[...,None]
out[bg]=o_bg[bg]
# inner ringing clamp: figure pixels just inside the outline
fig=~bg
inkm=(lum<70)&fig
d_out=cv2.distanceTransform((~inkm).astype(np.uint8),cv2.DIST_L2,5)  # distance to ink
# only consider inner side of outline: pixels that are within 3px of ink, and whose ink neighbour touches bg region (outline)
near_bg=cv2.dilate(bg.astype(np.uint8),np.ones((15,15),np.uint8))>0
outline_ink=inkm&(cv2.dilate(bg.astype(np.uint8),np.ones((7,7),np.uint8))>0)
d_ol=cv2.distanceTransform((~outline_ink).astype(np.uint8),cv2.DIST_L2,5)
gy,gx=np.gradient(cv2.GaussianBlur(d_ol,(0,0),1.5))
nrm=np.sqrt(gx*gx+gy*gy)+1e-6
zone=fig&(~inkm)&(d_ol>0)&(d_ol<=3.5)
ys,xs=np.where(zone)
step=(5.0-d_ol[ys,xs])
sx=np.clip(np.round(xs+gx[ys,xs]/nrm[ys,xs]*step).astype(int),0,W-1)
sy=np.clip(np.round(ys+gy[ys,xs]/nrm[ys,xs]*step).astype(int),0,H-1)
samp=a[sy,sx]
sl=samp.mean(1); pl=lum[ys,xs]
# skip hair / white shirt (sample very bright & yellowish or white)
hairish=(samp[:,0]>200)&(samp[:,2]<200)  # beige hair
whiteish=(sl>225)
ok=~(hairish|whiteish)
al=np.clip((sl-pl)/(sl-il+1e-3),0,1)
newv=samp*(1-al[:,None])+ink*al[:,None]
brighter=pl>sl+4
sel=ok&brighter
out[ys[sel],xs[sel]]=newv[sel]
print('inner clamp px',sel.sum())
Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8)).save(dst)
if len(sys.argv)>3: Image.fromarray((bg*255).astype(np.uint8)).save(sys.argv[3])
np.save(dst+'.bg.npy',bgimg.astype(np.float32))
