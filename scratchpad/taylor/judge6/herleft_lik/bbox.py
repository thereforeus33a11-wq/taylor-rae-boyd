from PIL import Image
import numpy as np, sys
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'front':'/home/user/kyoko-agent/taylor/front_v6.png','s0':D+'herleft__seedream-v5-5-edit__0.png','s1':D+'herleft__seedream-v5-5-edit__1.png','s10':D+'herleft__seedream-v5-5-edit__10.png','q0':D+'herleft__qwen-image-3-edit__0.png'}
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=im[5,5]
    d=np.abs(im-bg).sum(2)
    m=d>40
    ys,xs=np.where(m)
    print(k,im.shape,'bg',bg,'bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
