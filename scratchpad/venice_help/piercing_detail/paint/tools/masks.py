# Canon jewellery masks (1x) for the pieces, by colour + morphology. Shared by paint_piercings.py.
import numpy as np
from scipy import ndimage as ndi
BOX={ # 1x boxes (x0,y0,x1,y1) generous around each piece
 'septum':(816,418,860,448),'brow':(910,302,931,336),'vampR':(814,463,833,481),'vampL':(848,460,867,478),
 'helix':(992,350,1010,370),'midhelix':(982,374,1010,402),'lobeL':(950,408,972,446),'rim':(680,400,706,426),
 'lobeR':(716,428,750,464),'navel':(796,958,882,1012)}
def luma(a): return a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
def jewel_mask(im,key,dark_th=80,neutral=16):
    x0,y0,x1,y1=BOX[key]; sub=im[y0:y1,x0:x1].astype(float)
    L=luma(sub); rb=sub[...,0]-sub[...,2]
    dark=(L<dark_th)&(rb<neutral)
    m=ndi.binary_closing(dark,structure=np.ones((3,3)),iterations=1)|dark
    m=ndi.binary_fill_holes(m)
    lab,n=ndi.label(m)
    return m,(x0,y0)
