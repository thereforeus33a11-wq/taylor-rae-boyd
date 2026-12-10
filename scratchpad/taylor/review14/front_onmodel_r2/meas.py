from PIL import Image
import numpy as np, sys
from scipy import ndimage as ndi
def mask(f):
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(a[:40,:40].reshape(-1,3),axis=0)
    d=np.abs(a-bg).sum(2)
    m=d>30
    # largest component
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    k=np.argmax(sizes)+1
    m=lab==k
    m=ndi.binary_fill_holes(m)
    return a,m
for f in sys.argv[1:]:
    a,m=mask(f)
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    print(f, 'bbox y',ys[0],ys[-1],'x',xs[0],xs[-1])
    for y in range(ys[0],ys[-1],50):
        r=np.where(m[y])[0]
        # runs
        runs=[];s=None
        for x in range(m.shape[1]):
            if m[y,x] and s is None: s=x
            if not m[y,x] and s is not None: runs.append((s,x-1)); s=None
        print(y, runs)
