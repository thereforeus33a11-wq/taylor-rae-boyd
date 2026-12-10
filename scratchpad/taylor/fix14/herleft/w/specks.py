import sys; sys.path.insert(0,'tools')
import numpy as np, cv2
from lib14 import lum, load, skinness
img=load(sys.argv[1]); L=lum(img); sk=skinness(img)>0.5
med=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),9).astype(np.float32)
res=L-med
ink=(L<100).astype(np.uint8)
dist=cv2.distanceTransform(1-ink,cv2.DIST_L2,3)
skin=cv2.erode(sk.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
for sign,name in ((-1,'dark'),(1,'light')):
    m=(sign*res>float(sys.argv[2]))&skin&(dist>3)
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    comps=[(int(st[i,0]),int(st[i,1]),int(st[i,4]),int(np.abs(res[lab==i]).max())) for i in range(1,n) if st[i,4]<=20]
    print(name,len(comps)); print('  ',comps[:60])
