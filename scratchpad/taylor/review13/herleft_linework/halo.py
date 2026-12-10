import numpy as np, cv2, sys
from PIL import Image
p=sys.argv[1]; tag=sys.argv[2]
a=np.array(Image.open(p).convert('RGB')).astype(int)
bgc=np.array([202,202,202])
d=np.abs(a-bgc).max(2)
bgm=(d<=3).astype(np.uint8)
# connected to border
n,lab=cv2.connectedComponents(bgm,connectivity=4)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
border.discard(0)
BG=np.isin(lab,list(border))
# enclosed bg-colored holes
holes=(bgm>0)&~BG
nh,lh,st,_=cv2.connectedComponentsWithStats(holes.astype(np.uint8),connectivity=4)
print(tag,'enclosed bg-colour components:',nh-1)
for i in range(1,nh):
    x,y,w,h,ar=st[i]
    if ar>=3: print('  hole',x,y,x+w,y+h,ar)
# fringe: non-bg pixels touching BG
k=np.ones((3,3),np.uint8)
near=cv2.dilate(BG.astype(np.uint8),k)>0
fr=near&~BG
lum=a.mean(2)
light=fr&(lum>206)
print(tag,'fringe px',fr.sum(),'light fringe (>206)',light.sum())
nl,ll,sl,_=cv2.connectedComponentsWithStats(light.astype(np.uint8),connectivity=8)
for i in range(1,nl):
    x,y,w,h,ar=sl[i]
    if ar>=2: print('  light',x,y,x+w,y+h,ar, a[y+h//2,x+w//2])
# isolated specks in BG region: non-bg components not connected to figure
fg=~BG
nf,lf,sf,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=8)
order=np.argsort(-sf[1:,4])+1
print(tag,'fg components',nf-1,'largest',sf[order[0],4])
for i in order[1:40]:
    x,y,w,h,ar=sf[i]; print('  fgcomp',x,y,x+w,y+h,ar)
