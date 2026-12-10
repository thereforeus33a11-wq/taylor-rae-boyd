import numpy as np
from PIL import Image
from scipy import ndimage as ndi
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
for v,sole in [('front',2401),('back',2406),('herleft',2380)]:
    a=np.asarray(Image.open(I+v+'/clothed_v14clean.png').convert('RGB')).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    red=(r>120)&(r-g>60)&(r-b>40)
    red[:1100-300]=False  # only below y 800
    lab,n=ndi.label(red)
    sizes=ndi.sum(red,lab,range(1,n+1))
    big=[i+1 for i,s in enumerate(sizes) if s>1500]
    bare=np.asarray(Image.open(I+v+'/bare_v14clean.png').convert('RGB')).astype(int)
    m=np.abs(bare-201).sum(2)>40
    for i in big:
        ys,xs=np.nonzero(lab==i)
        # fingertip: lowest figure pixel in the column band of the glove
        x0,x1=xs.min(),xs.max()
        col=m[:, x0:x1+1]
        rows=np.nonzero(col.any(1))[0]
        low=rows[rows<sole-200].max() if len(rows) else -1
        print(v,'glove x %d-%d  top y %d (h %d)  bottom y %d (h %d)  fig-low-in-band y %d (h %d)'%(x0,x1,ys.min(),sole-ys.min(),ys.max(),sole-ys.max(),low,sole-low))
