import sys
from PIL import Image
import numpy as np, cv2
src,out=sys.argv[1],sys.argv[2]
im=np.array(Image.open(src).convert('RGB')).astype(np.float32)
R,G,B=im[...,0],im[...,1],im[...,2]
L=0.3*R+0.59*G+0.11*B
skin=((R>170)&(R>G+20)&(G>B+5)).astype(np.uint8)
skin=cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
# exclude near ink: dark pixels
ink=(L<90).astype(np.uint8)
inkd=cv2.dilate(ink,np.ones((9,9),np.uint8))
med=cv2.medianBlur(L.astype(np.uint8),11).astype(np.float32)
d=med-L
cand=(d>18)&(skin>0)&(inkd==0)
n,lab,st,cen=cv2.connectedComponentsWithStats(cand.astype(np.uint8))
pts=[]
for i in range(1,n):
    if 1<=st[i,4]<=20:
        pts.append((int(cen[i,0]),int(cen[i,1]),int(st[i,4]),float(d[lab==i].max())))
print(len(pts))
for p in sorted(pts,key=lambda p:(p[1],p[0])): print(p)
vis=Image.open(src).convert('RGB')
from PIL import ImageDraw
dr=ImageDraw.Draw(vis)
for x,y,a,dd in pts: dr.ellipse((x-7,y-7,x+7,y+7),outline=(0,200,0),width=2)
vis.save(out)
