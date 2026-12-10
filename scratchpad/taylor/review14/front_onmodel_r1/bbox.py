import sys,numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[-20:].reshape(-1,3)]),axis=0)
    d=np.abs(a-bg).sum(2)
    m=d>40
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    print(f,a.shape,bg, 'y',ys.min(),ys.max(),'x',xs.min(),xs.max())
