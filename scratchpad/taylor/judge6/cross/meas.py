import sys
import numpy as np
from PIL import Image
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'front':'/home/user/kyoko-agent/taylor/front_v6.png',
'hl10':V+'herleft__seedream-v5-5-edit__10.png','hl1':V+'herleft__seedream-v5-5-edit__1.png',
'hr1':V+'herright__seedream-v5-5-edit__1.png','hrp0':V+'herright__seedream-v5-pro-edit__0.png',
'bk0':V+'back__seedream-v5-5-edit__0.png','bk1':V+'back__seedream-v5-5-edit__1.png'}
for k,f in files.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(np.concatenate([a[:20,:20].reshape(-1,3),a[:20,-20:].reshape(-1,3)]),axis=0)
    d=np.abs(a-bg).sum(2)
    m=d>40
    rows=np.where(m.sum(1)>2)[0]
    cols=np.where(m.sum(0)>2)[0]
    # dark ink pixels
    ink=(a.sum(2)<200)
    irows=np.where(ink.sum(1)>0)[0]
    print(k,a.shape,'bg',bg,'rows',rows.min(),rows.max(),'cols',cols.min(),cols.max(),'ink rows',irows.min(),irows.max())
