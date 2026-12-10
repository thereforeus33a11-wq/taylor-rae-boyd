from PIL import Image
import numpy as np, sys
from scipy import ndimage as ndi
def mask(f):
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(a[:30,:30].reshape(-1,3),axis=0)
    m=np.abs(a-bg).sum(2)>24
    lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sz)+1)
    return a,m
for f in sys.argv[1:]:
    a,m=mask(f)
    H,W=m.shape
    r,g,b=a[...,0],a[...,1],a[...,2]
    red=(r>120)&(g<70)&(b<80)&(r>g+60)
    # glove regions: red in rows 950-1300
    gl=red.copy(); gl[:900]=False; gl[1400:]=False
    lab,n=ndi.label(gl); sz=ndi.sum(gl,lab,range(1,n+1))
    objs=ndi.find_objects(lab)
    for i in np.argsort(-sz)[:2]:
        sl=objs[i]; print(f,'glove y',sl[0].start,sl[0].stop,'x',sl[1].start,sl[1].stop)
    # lowest point of mask in outer columns (hands): the hand is separate run left of the leg
    ys=np.where(m.any(1))[0]
    sole=ys[-1]
    print('  sole',sole)
