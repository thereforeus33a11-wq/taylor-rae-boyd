import sys
import numpy as np
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files=['/home/user/kyoko-agent/taylor/front_v6.png']+[D+f for f in ['herright__seedream-v5-5-edit__1.png','herright__seedream-v5-5-edit__10.png','herright__seedream-v5-pro-edit__0.png','herright__seedream-v5-5-edit__0.png']]
for f in files:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[:, :20].reshape(-1,3)]),axis=0)
    d=np.abs(a-bg).sum(2)
    m=d>40
    rows=np.where(m.sum(1)>2)[0]
    cols=np.where(m.sum(0)>2)[0]
    print(f.split('/')[-1], 'bg',bg, 'rows',rows.min(),rows.max(),'cols',cols.min(),cols.max())
