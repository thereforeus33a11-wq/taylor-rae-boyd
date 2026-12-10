import sys
from PIL import Image
import numpy as np
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'s0':D+'herleft__seedream-v5-5-edit__0.png','s1':D+'herleft__seedream-v5-5-edit__1.png','s10':D+'herleft__seedream-v5-5-edit__10.png','q0':D+'herleft__qwen-image-3-edit__0.png','front':'/home/user/kyoko-agent/taylor/front_v6.png'}
for k,f in files.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=a[5:40,5:40].reshape(-1,3).mean(0)
    d=np.abs(a-bg).sum(2)
    m=d>40
    rows=np.where(m.sum(1)>2)[0]
    cols=np.where(m.sum(0)>2)[0]
    print(k,a.shape,'bg',bg.round(),'rows',rows[0],rows[-1],'cols',cols[0],cols[-1])
