import sys
import numpy as np
from PIL import Image
f=sys.argv[1]
im=np.array(Image.open(f).convert('RGB')).astype(int)
bg=np.median(np.concatenate([im[:20].reshape(-1,3),im[:,:20].reshape(-1,3)]),axis=0)
d=np.abs(im-bg).sum(2)
mask=d>40
h,w=mask.shape
print('size',w,h,'bg',bg)
rows=np.where(mask.any(1))[0]; print('top',rows.min(),'bottom',rows.max())
for y in range(0,h,40):
    xs=np.where(mask[y])[0]
    if len(xs)==0: continue
    # segments
    segs=[];s=xs[0];p=xs[0]
    for x in xs[1:]:
        if x>p+3: segs.append((s,p)); s=x
        p=x
    segs.append((s,p))
    print(y, [(a,b,b-a) for a,b in segs if b-a>4])
