# Skull feature masks from the canon (1x, box NAVBOX): silhouette, eye sockets, nose, teeth gaps; plus balls/bar
import numpy as np
from scipy import ndimage as ndi
from common import luma, disk
NAVBOX=(796,956,884,1012)
def skull_masks(im):
    x0,y0,x1,y1=NAVBOX; sub=im[y0:y1,x0:x1].astype(float)
    L=luma(sub); rb=sub[...,0]-sub[...,2]
    yy,xx=np.mgrid[y0:y1,x0:x1]+0.5
    metal=((rb<14)&(L>60))|((L<90)&(rb<30))
    metal=ndi.binary_fill_holes(ndi.binary_closing(metal,disk(1)))
    zone=(((xx-838)/18.5)**2+((yy-983)/20.5)**2<1)|((np.abs(xx-840)<12.5)&(yy>990)&(yy<1004.5))
    sil=ndi.binary_opening(metal&zone,disk(2.2))
    sil=ndi.binary_fill_holes(sil)
    lab,n=ndi.label(sil); sil=lab==lab[984-y0,838-x0]
    inner=ndi.binary_erosion(sil,disk(1.6))
    dark=(L<70)&inner
    lab,n=ndi.label(dark)
    feats={}
    for i in range(1,n+1):
        m=lab==i; cy,cx=ndi.center_of_mass(m); a=m.sum()
        feats[i]=(cx+x0+0.5,cy+y0+0.5,a)
    return dict(sil=sil,dark=dark,lab=lab,feats=feats,box=NAVBOX)
