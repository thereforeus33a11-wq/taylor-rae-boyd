import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
B=T+'/fix16/defs/back'
ld=lambda p: np.array(Image.open(p).convert('RGB'))
b14=ld(T+'/fix14/back/bare_v14.png'); c14=ld(T+'/fix14/back/clothed_v14.png')
b16=ld(B+'/out/back_bare_defs_composite.png'); c16=ld(B+'/out/back_clothed_defs_composite.png')
L=lambda a: dl.luma(a.astype(float))
db=L(b14)-L(b16); dc=L(c14)-L(c16)
fb=dl.figure_masks(b14); fc=dl.figure_masks(c14)
shared=fb['skin']&fc['skin']&(np.abs(b14.astype(int)-c14.astype(int)).max(-1)==0)
d=np.abs(db-dc)
print('identical shared skin px', int(shared.sum()), ' |delta_b - delta_c| max %.2f, px>1: %d, px>2: %d'%(d[shared].max(), int((d[shared]>1).sum()), int((d[shared]>2).sum())))
ys,xs=np.nonzero(shared&(d>1))
if len(ys): print('  >1 at bbox', xs.min(),ys.min(),xs.max(),ys.max(), list(zip(xs[:6],ys[:6])))
# denim changed?
a=c14.astype(float); den=(a[...,2]>a[...,0]+15)&~fc['skin']
ch=np.any(c16!=c14,axis=-1)
print('clothed: denim/blue px changed:', int((ch&den).sum()))
chb=np.any(b16!=b14,axis=-1)
print('changed px bare %d clothed %d'%(chb.sum(), ch.sum()))
# seam test
for nm,a14,dd,fm in (('bare',L(b14),db,fb),('clothed',L(c14),dc,fc)):
    g=ndi.gaussian_filter(a14,0.7)
    smooth=(np.abs(ndi.sobel(g,0))+np.abs(ndi.sobel(g,1)))<12
    ok=smooth&ndi.binary_erosion(fm['skin'],iterations=1)&(a14>90)
    jx=np.abs(np.diff(dd,axis=1)); jy=np.abs(np.diff(dd,axis=0))
    bx=(jx>=4)&ok[:,1:]&ok[:,:-1]; by=(jy>=4)&ok[1:,:]&ok[:-1,:]
    pts=list(zip(*np.nonzero(bx)))+list(zip(*np.nonzero(by)))
    print(f'{nm} seam test (adjacent drop jump >= 4 luma on smooth skin): {len(pts)} px', [(int(x),int(y)) for y,x in pts[:12]])
# cluster seam hits
for nm,a14,dd,fm in (('bare',L(b14),db,fb),):
    g=ndi.gaussian_filter(a14,0.7)
    smooth=(np.abs(ndi.sobel(g,0))+np.abs(ndi.sobel(g,1)))<12
    ok=smooth&ndi.binary_erosion(fm['skin'],iterations=1)&(a14>90)
    jx=np.abs(np.diff(dd,axis=1)); jy=np.abs(np.diff(dd,axis=0))
    m=np.zeros_like(ok); m[:,1:]|=(jx>=4)&ok[:,1:]&ok[:,:-1]; m[1:,:]|=(jy>=4)&ok[1:,:]&ok[:-1,:]
    lab,n=ndi.label(ndi.binary_dilation(m,iterations=2))
    for i,sl in enumerate(ndi.find_objects(lab)):
        cnt=int(m[sl].sum())
        if cnt>=3: print('  cluster x %d-%d y %d-%d: %d px'%(sl[1].start,sl[1].stop,sl[0].start,sl[0].stop,cnt))
