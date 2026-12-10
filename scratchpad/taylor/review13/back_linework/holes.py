import sys, numpy as np, cv2
from PIL import Image
p=sys.argv[1]; out=sys.argv[2]
a=np.array(Image.open(p).convert('RGB')).astype(int)
d=np.abs(a-np.array([203,202,203])).max(2)
nb=(d<=3).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(nb,connectivity=4)
bgl=lab[0,0]
res=[]
for i in range(1,n):
    if i==bgl: continue
    x,y,w,h,ar=st[i]
    res.append((ar,x,y,w,h))
res.sort(key=lambda r:-r[0])
print(len(res),'enclosed bg-coloured comps')
for r in res[:80]: print(r)
vis=(a*0.4+255*0.6).astype(np.uint8)
m=(nb>0)&(lab!=bgl)
vis[m]=[255,0,0]
Image.fromarray(vis).save(out)
