from PIL import Image
import numpy as np, sys
from scipy import ndimage as ndi
def mask(f):
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.array([201,201,201])
    d=np.abs(a-bg).sum(2)
    m=d>24
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    k=np.argmax(sizes)+1
    m=lab==k
    return a,m
a,ma=mask(sys.argv[1]); b,mb=mask(sys.argv[2])
x=np.zeros(ma.shape+(3,),np.uint8)+255
x[ma&mb]=(180,180,180)
x[ma&~mb]=(255,0,0)   # only clothed
x[~ma&mb]=(0,0,255)   # only bare
Image.fromarray(x).save(sys.argv[3])
d1=ma&~mb; d2=~ma&mb
lab,n=ndi.label(d1|d2)
objs=ndi.find_objects(lab)
sz=ndi.sum(d1|d2,lab,range(1,n+1))
for i in np.argsort(-sz)[:30]:
    sl=objs[i]; print('size',int(sz[i]),'y',sl[0].start,sl[0].stop,'x',sl[1].start,sl[1].stop, 'clothedonly' if d1[sl][lab[sl]==i+1].any() else 'bareonly')
