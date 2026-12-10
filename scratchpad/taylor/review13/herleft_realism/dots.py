import numpy as np, cv2, sys
from PIL import Image
p=sys.argv[1]
im=np.array(Image.open(p)).astype(np.float32)
L=im.mean(2)
bg=cv2.medianBlur(L.astype(np.uint8),11).astype(np.float32)
d=bg-L
R,G,B=[im[...,i] for i in range(3)]
skinish=(R>150)&(R>G)&(G>=B-5)
# local skin neighbourhood
sk=cv2.dilate((skinish).astype(np.uint8),np.ones((3,3)))
cand=((d>14)&(cv2.erode(skinish.astype(np.uint8),np.ones((9,9)))>0)).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(cand)
out=[]
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a<=30 and w<=8 and h<=8:
        out.append((int(cen[i][0]),int(cen[i][1]),int(a),round(float(d[lab==i].max()),1)))
print(len(out))
for o in sorted(out,key=lambda t:t[1]): print(o)
