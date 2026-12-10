import sys
from PIL import Image
import numpy as np, cv2
from scipy import ndimage as ndi
path,out=sys.argv[1],sys.argv[2]
im=np.array(Image.open(path).convert('RGB')).astype(np.float32)
R,G,B=im[...,0],im[...,1],im[...,2]
L=0.299*R+0.587*G+0.114*B
H,W=L.shape
# background: near grey, connected to border
greyish=(np.abs(R-G)<7)&(np.abs(G-B)<7)&(L>185)&(L<220)
lab,n=ndi.label(greyish)
border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])); border=border[border>0]
bg=np.isin(lab,border)
bgL=np.median(L[bg]); print('bg luma',bgL, np.percentile(R[bg],[1,50,99]))
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
D=cv2.morphologyEx(L,cv2.MORPH_CLOSE,k)-L
q=(R-G)/np.maximum(R-B,1)
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_RGB2HSV_FULL).astype(np.float32); Hd=hsv[...,0]*360/256; S=hsv[...,1]/255
plain=(D<14)&(L>95)&~bg
lab,n=ndi.label(plain,structure=[[0,1,0],[1,1,1],[0,1,0]])
idx=np.arange(1,n+1)
cnt=ndi.sum(np.ones_like(L),lab,idx)
mq=ndi.median(q,lab,idx); mh=ndi.median(Hd,lab,idx); ms=ndi.median(S,lab,idx); mb=ndi.median(B-R,lab,idx)
isskin=(mq>0.53)&(mh<31)&(ms>0.15)&(ms<0.62)&(mb<-25)
cls=np.zeros(n+1,np.uint8); cls[1:][isskin]=1
skin_seed=cls[lab]==1
# drop tiny components unless pixel colour itself is skin-like
print('components',n,'skin comps',isskin.sum())
vis=(im*0.35).astype(np.uint8)
vis[skin_seed]=(np.array([255,120,60])*0.6+im[skin_seed]*0.4).astype(np.uint8)
vis[bg]=(40,40,40)
Image.fromarray(vis).resize((W//3,H//3),Image.LANCZOS).save(out)
