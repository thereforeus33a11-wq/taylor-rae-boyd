import sys; sys.path.insert(0,'tools')
from lib import *
A=np.load('w/hl_frk_A.npy').astype(np.float32)
print('A max',A.max(),'px>0.02',(A>0.02).sum())
ys,xs=np.nonzero(A>0.02); print('bbox',xs.min(),ys.min(),xs.max(),ys.max())
def unfreckle(img):
    m=(A>0.015)
    m=cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(bool)
    # fill each pixel from a normalised blur of the non-dot pixels nearby (dots are 1-3.5 px)
    c=(~m).astype(np.float32)
    out=img.copy()
    for s in (1.5,3.0,6.0):
        num=cv2.GaussianBlur(img*c[...,None],(0,0),s); den=cv2.GaussianBlur(c,(0,0),s)[...,None]
        ref=num/np.maximum(den,1e-4)
        ok=(den[...,0]>0.08)&m
        out[ok]=ref[ok]; m=m&~ok
        if not m.any(): break
    return out
if __name__=='__main__':
    for src,dst in [('w/C0.png','w/C0a.png'),('w/B0hl.png','w/B0a.png')]:
        a=load(src); o=unfreckle(a); save(o,dst)
        d=np.abs(o-a).max(-1); print(dst,'changed px',(d>3).sum())
