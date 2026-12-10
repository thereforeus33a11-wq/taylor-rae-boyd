import sys, numpy as np
from PIL import Image
# usage: samp.py src r x y [x y ...]  -> median RGB of (2r+1)^2 patch
src=sys.argv[1]; r=int(sys.argv[2]); pts=list(map(int,sys.argv[3:]))
a=np.asarray(Image.open(src).convert('RGB')).astype(int)
for i in range(0,len(pts),2):
    x,y=pts[i],pts[i+1]
    p=a[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
    m=np.median(p,0).astype(int); s=p.std(0).mean()
    print(f'({x},{y}) med={tuple(int(v) for v in m)} std={s:.1f}')
