import sys, numpy as np, cv2; from PIL import Image
from skimage.color import rgb2lab
T=np.array(Image.open('../../tall5/T5.png').convert('RGB')).astype(np.float32); C=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
lt=rgb2lab(T/255); lc=rgb2lab(C/255)
db=lc[...,2]-lt[...,2]; dL=lc[...,0]-lt[...,0]
H,W=db.shape; YY=np.mgrid[0:H,0:W][0]
skin=(C[...,0]>150)&(C[...,0]>=C[...,1])&(YY>560)&(YY<1440)
cool=skin&(db<-3.5)
# lavender = bluish relative to local surroundings in the result itself
bloc=cv2.GaussianBlur(lc[...,2].astype(np.float32),(0,0),5)
lav=skin&(lc[...,2]<bloc-2.5)&(dL>2)
print(sys.argv[1],'cooler-than-T5 px',int(cool.sum()),'locally-bluish+lighter px',int(lav.sum()))
vis=np.zeros((H,W,3),np.uint8); vis[...,1]=(skin*60).astype(np.uint8); vis[cool]=(255,0,255); vis[lav]=(0,255,255)
Image.fromarray(vis[560:1440,100:1840]).resize((870,440)).save('view/coolmap_'+sys.argv[2]+'.png')
