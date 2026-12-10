import numpy as np, cv2
from PIL import Image
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/front/'
c=np.array(Image.open(F+'clothed_v13.png')).astype(int)
b=np.array(Image.open(F+'bare_v13.png')).astype(int)
g=cv2.imread('garm_mask.png',0)>0
d=np.abs(c-b).max(2)>30
gd=cv2.dilate(g.astype(np.uint8),np.ones((41,41),np.uint8))>0
m=(d&~gd).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5),np.uint8)))
order=np.argsort(-st[1:,4])+1
for i in order[:40]:
    x,y,w,h,a=st[i]
    if a<30: break
    print(x,y,x+w,y+h,a)
vis=b.astype(np.uint8).copy()
vis[m>0]=(255,0,255)
Image.fromarray(vis).resize((848,1264)).save('diffout_vis.png')
