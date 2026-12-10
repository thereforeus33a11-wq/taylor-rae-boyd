import sys, numpy as np, cv2
from PIL import Image
p=sys.argv[1]; out=sys.argv[2]
a=np.array(Image.open(p).convert('RGB')).astype(int)
H,W,_=a.shape
lum=(a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114)
d=np.abs(a-np.array([203,202,203])).max(2)
# background: connected to corner through near-bg pixels
nb=(d<=6).astype(np.uint8)
n,lab=cv2.connectedComponents(nb,connectivity=4)
bgl=lab[0,0]; bg=lab==bgl
print('bg pixels',bg.sum())
# deviant pixels not in bg
dev=~bg
n2,lab2,st,cen=cv2.connectedComponentsWithStats(dev.astype(np.uint8),connectivity=8)
order=np.argsort(-st[:,4])
print('components',n2)
big=order[1] if order[0]==0 else order[0]
# list all components except background label and largest
res=[]
for i in range(1,n2):
    if st[i,4]==st[1:,4].max(): continue
    x,y,w,h,ar=st[i]
    m=lab2==i
    col=a[m].mean(0)
    res.append((ar,x,y,w,h,col.round().astype(int).tolist(), int(d[m].max())))
res.sort(key=lambda r:-r[0])
for r in res[:60]: print(r)
# halo: pixels adjacent to bg which are not ink: measure their color relative to bg
k=np.ones((3,3),np.uint8)
bgd=cv2.dilate(bg.astype(np.uint8),k).astype(bool)
edge=bgd & ~bg
light=edge & (lum>lum[0,0]+6)
tint=edge & (np.abs(a[...,2]-a[...,0])>12) & (lum>150)
print('edge px',edge.sum(),'light edge px',light.sum(),'tinted light edge',tint.sum())
vis=np.zeros((H,W,3),np.uint8)+255
vis[light]=[255,0,0]; vis[tint]=[0,0,255]
ys,xs=np.where(light|tint)
cv2.imwrite(out,vis[...,::-1])
# cluster coords
if len(xs):
    m=(light|tint).astype(np.uint8)
    m=cv2.dilate(m,np.ones((7,7),np.uint8))
    n3,l3,s3,c3=cv2.connectedComponentsWithStats(m)
    L=[tuple(s3[i]) for i in range(1,n3)]
    L.sort(key=lambda r:-r[4])
    for r in L[:50]: print('halo cluster',r)
