import numpy as np
from PIL import Image
import glob
fs=['v3/FRONT_N21.png']+sorted(glob.glob('v2/n21right__*.png'))
for f in fs:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[-20:].reshape(-1,3)]),axis=0)
    d=np.abs(a-bg).sum(2)>40
    ys,xs=np.where(d)
    rows=np.where(d.sum(1)>3)[0]
    H,W=d.shape
    # head height: find visor? skip. report bbox
    print(f.split('/')[-1], W,H, 'bbox y',rows.min(),rows.max(),'h',rows.max()-rows.min(),'frac',round((rows.max()-rows.min())/H,3), 'bg',bg)
