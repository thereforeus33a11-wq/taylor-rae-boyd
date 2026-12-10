# Canon jewellery masks for the hoops (1x, local to BOX), by colour: chrome is neutral (r-b <= 5) or dark & near-neutral.
import numpy as np
from scipy import ndimage as ndi
from common import luma
BOX={'septum':(816,416,860,450),'midhelix':(982,372,1010,402),'lobeL':(948,404,974,448),'rim':(678,398,708,428),
     'lobeR':(714,426,752,466)}
def excl(key,xx,yy):
    if key=='lobeL': return (xx<952.5)|((xx>967.6)&(yy<425))   # white strand; lobe outline tail
    if key=='lobeR': return ((xx-0.62*(yy-426))>741)|(xx>740.8)   # white strand; lobe outline tail
    if key=='rim': return (xx-0.45*(yy-398))>697.5        # pale skin/rim strip on the right
    if key=='midhelix': return yy<378
    return np.zeros_like(xx,bool)
def canon_mask(im,key):
    x0,y0,x1,y1=BOX[key]; sub=im[y0:y1,x0:x1].astype(float)
    L=luma(sub); rb=sub[...,0]-sub[...,2]
    yy,xx=np.mgrid[y0:y1,x0:x1]+0.5
    m=((rb<=5)&(L<250))|((L<75)&(rb<16))
    if key=='septum': m=((rb<=12)&(L>150))|((L<80)&(rb<22))
    m&=~excl(key,xx,yy)
    m=ndi.binary_opening(m,np.ones((2,2)))|(m&(L<70))
    m=ndi.binary_fill_holes(ndi.binary_closing(m,np.ones((2,2))))
    lab,n=ndi.label(m)
    if n>1:
        sz=ndi.sum(m,lab,range(1,n+1)); keep=[i+1 for i,s in enumerate(sz) if s>=12]
        m=np.isin(lab,keep)
    return m
