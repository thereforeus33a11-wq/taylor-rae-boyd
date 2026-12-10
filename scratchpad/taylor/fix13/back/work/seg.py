import numpy as np, cv2
from PIL import Image
a=np.array(Image.open('/home/user/kyoko-agent/taylor/back_v12.png').convert('RGB')).astype(np.float32)
H,W=a.shape[:2]
lum=a.mean(2)
sat=a.max(2)-a.min(2)
# candidate bg: bright, low saturation
cand=((lum>150)&(sat<28)).astype(np.uint8)
n,lab=cv2.connectedComponents(cand,connectivity=4)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border))
print('bg frac',bg.mean())
# fill holes of figure: figure = not bg; check enclosed bg pockets (e.g. between arm and body)
fig=~bg
n2,lab2,st,_=cv2.connectedComponentsWithStats(fig.astype(np.uint8),connectivity=8)
print('fig comps',n2, sorted(st[1:,4])[-5:])
Image.fromarray((bg*255).astype(np.uint8)).save('bgmask_v12.png')
