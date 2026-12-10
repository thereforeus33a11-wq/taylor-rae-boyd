from PIL import Image
import numpy as np, sys
from scipy import ndimage as ndi
sys.path.insert(0,'.')
def mask(a):
    bg=np.median(a[:30,:30].reshape(-1,3),axis=0)
    d=np.abs(a-bg).sum(2)
    m=d>24
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    m=lab==(np.argmax(sizes)+1)
    return m
F=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
B=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(int)
B=B[:,::-1]  # mirror back
mf=mask(F); mb=mask(B)
# align: front midline 800, sole 2415 ; back mirrored midline = 1663-827=836, sole 2436
dx=int(sys.argv[4]); dy=int(sys.argv[5])
H,W=mf.shape
mb2=np.zeros((H,W),bool)
ys,xs=np.where(mb)
ys2=ys+dy; xs2=xs+dx
ok=(ys2>=0)&(ys2<H)&(xs2>=0)&(xs2<W)
mb2[ys2[ok],xs2[ok]]=True
# make overlay: front image at 50%, edges
ef=mf ^ ndi.binary_erosion(mf,iterations=2)
eb=mb2 ^ ndi.binary_erosion(mb2,iterations=2)
out=(F*0.55+255*0.45).astype(np.uint8)
out[ef]=(255,0,0); out[eb]=(0,90,255)
Image.fromarray(out).save(sys.argv[3])
