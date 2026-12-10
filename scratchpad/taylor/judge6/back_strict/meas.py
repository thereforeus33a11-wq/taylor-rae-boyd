import sys
import numpy as np
from PIL import Image
files = {
 'front':'/home/user/kyoko-agent/taylor/front_v6.png',
 's0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__0.png',
 's1':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__1.png',
 's10':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__10.png',
 'q0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__qwen-image-3-edit__0.png',
}
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    h,w,_=im.shape
    bg=np.median(np.concatenate([im[:20].reshape(-1,3),im[:, :20].reshape(-1,3)]),axis=0)
    d=np.abs(im-bg).sum(2)
    # dark ink mask
    ink=(im.sum(2)<200)
    m=d>40
    rows=np.where(m.sum(1)>3)[0]
    top,bot=rows[0],rows[-1]
    print(k,(w,h),'bg',bg,'top',top,'bot',bot,'H',bot-top)
