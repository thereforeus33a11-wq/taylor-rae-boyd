import sys
from PIL import Image
import numpy as np, cv2
src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6])
im=np.array(Image.open(src).convert('RGB')).astype(np.float32)[y0:y1,x0:x1]
R,G,B=im[...,0],im[...,1],im[...,2]
L=0.3*R+0.59*G+0.11*B
skin=((R>170)&(R>G+20)&(G>B+5)).astype(np.uint8)
skin=cv2.erode(skin,np.ones((7,7),np.uint8))
ink=(L<90).astype(np.uint8); inkd=cv2.dilate(ink,np.ones((9,9),np.uint8))
med=cv2.medianBlur(L.astype(np.uint8),11).astype(np.float32)
d=med-L
cand=(d>15)&(skin>0)&(inkd==0)
n,lab,st,cen=cv2.connectedComponentsWithStats(cand.astype(np.uint8))
A=[];C=[]
for i in range(1,n):
    if 1<=st[i,4]<=25: A.append(st[i,4]); C.append(d[lab==i].max())
A=np.array(A);C=np.array(C)
area=skin.sum()
print(src.split('/')[-2],'n',len(A),'skin px',area,'per 10k px %.1f'%(1e4*len(A)/area),'area med %.1f'%np.median(A),'contrast med %.0f p90 %.0f'%(np.median(C),np.percentile(C,90)))
