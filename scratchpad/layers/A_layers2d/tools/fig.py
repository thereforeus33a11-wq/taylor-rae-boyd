import numpy as np, cv2, sys
from PIL import Image
A='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/A_layers2d'
im=np.asarray(Image.open(A+'/src/clothed_front_v2.png').convert('RGB')).astype(np.float32)
H,W,_=im.shape
# local bg estimate: median of the border-ish bg; treat bg as near-neutral grey with value 160-200
r,g,b=im[...,0],im[...,1],im[...,2]
mx=im.max(2); mn=im.min(2)
neutral=(mx-mn)<14
val=im.mean(2)
cand=neutral&(val>158)&(val<200)
cand=cv2.morphologyEx(cand.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(cand,connectivity=4)
# components touching border
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border))
print('bg frac',bg.mean())
fig=~bg
n2,lab2,st2,_=cv2.connectedComponentsWithStats(fig.astype(np.uint8),connectivity=8)
order=np.argsort(-st2[1:,4])[:6]+1
for i in order: print(i,st2[i])
np.save(A+'/work/bg0.npy',bg)
Image.fromarray((fig*255).astype(np.uint8)).resize((416,624)).save(A+'/work/fig0_small.png')
