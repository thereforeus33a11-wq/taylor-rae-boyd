#!/usr/bin/env python3
"""halo.py: light fringes next to ink (pixels within 2 px of ink, >=18 luma brighter than the 9x9 median of the
non-ink surroundings), clustered; v17 (changed area) vs v14 (same mask)."""
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
m=np.asarray(Image.open(T+'fix16/face17/final/head_mask.png'))>0
for name,p,ref in [('v17c',T+'fix16/face17/final/clothed_v17face.png',T+'fix14/front/clothed_v14.png'),
                   ('v17b',T+'fix16/face17/final/bare_v17face.png',T+'fix14/front/bare_v14.png'),
                   ('v14c',T+'fix14/front/clothed_v14.png',None)]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); Y=a@np.array([.299,.587,.114],np.float32)
    area=m.copy()
    if ref is not None:
        b=np.asarray(Image.open(ref).convert('RGB')); area&=(np.asarray(Image.open(p).convert('RGB'))!=b).any(-1)
    ink=Y<60
    near=ndi.binary_dilation(ink,iterations=2)&~ink
    Yn=Y.copy(); Yn[ink]=np.nan
    # median of non-ink in 9x9 via percentile filter on masked: approximate with median of Y where ink replaced by local max
    Yfill=Y.copy(); Yfill[ink]=ndi.maximum_filter(Y,size=5)[ink]
    med=ndi.median_filter(Yfill,size=9)
    hal=near&area&(Y>med+18)&(Y<250)
    # exclude highlights that are flat white strokes: require saturation of the pixel lower than surroundings (whitish/grey fringe)
    lab,n=ndi.label(hal,structure=np.ones((3,3)))
    comps=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        k=int((lab[sl]==i+1).sum())
        if k>=5: comps.append((sl[1].start,sl[0].start,sl[1].stop,sl[0].stop,k))
    print(name,'halo px',int(hal.sum()),'clusters>=5:',len(comps))
    for c in sorted(comps,key=lambda c:-c[4])[:14]: print('   x%d-%d y%d-%d n=%d'%(c[0],c[2],c[1],c[3],c[4]))
