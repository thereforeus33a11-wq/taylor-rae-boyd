import numpy as np, cv2, sys
from PIL import Image
p=sys.argv[1]
im=np.array(Image.open(p)).astype(np.float32)
L=im.mean(2)
bgR=cv2.medianBlur(im.astype(np.uint8),13).astype(np.float32)
bL=bgR.mean(2)
d=bL-L
R,G,B=[bgR[...,i] for i in range(3)]
skin=(R>170)&(R-G>=28)&(G-B>=12)&(R-B>=50)
skin=cv2.erode(skin.astype(np.uint8),np.ones((7,7)))>0
cand=((d>12)&skin).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(cand)
out=[]
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a<=40 and w<=9 and h<=9:
        out.append((int(cen[i][0]),int(cen[i][1]),int(a),round(float(d[lab==i].max()),1)))
print(len(out))
for o in sorted(out,key=lambda t:t[1]): print(o)
