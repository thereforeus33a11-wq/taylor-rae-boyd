import numpy as np
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'c1':'herright__seedream-v5-5-edit__1.png','c10':'herright__seedream-v5-5-edit__10.png','pro0':'herright__seedream-v5-pro-edit__0.png','c0':'herright__seedream-v5-5-edit__0.png'}
HH={'c1':319,'c10':316,'pro0':306,'c0':340}
for k,f in files.items():
    a=np.asarray(Image.open(D+f).convert('L')).astype(int)
    print(k)
    for y in range(900,2450,50):
        xs=np.where(a[y]<90)[0]
        if len(xs)==0: print(y,'-'); continue
        print(y, xs.min(), xs.max(), xs.max()-xs.min(), round((xs.max()-xs.min())/HH[k],2))
