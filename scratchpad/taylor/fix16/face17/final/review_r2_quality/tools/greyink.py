#!/usr/bin/env python3
"""greyink.py: skeleton of dark strokes in the changed head area; flags stroke runs whose core is grey (min luma in 3x3 > 70),
i.e. weak/grey ink, and draws them on a 3x overlay. Same for v14 over the same mask for reference."""
import numpy as np, json
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
m=np.asarray(Image.open(T+'fix16/face17/final/head_mask.png'))>0
res={}
for name,p,ref in [('v17c',T+'fix16/face17/final/clothed_v17face.png',T+'fix14/front/clothed_v14.png'),
                   ('v14c',T+'fix14/front/clothed_v14.png',None)]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); Y=a@np.array([.299,.587,.114],np.float32)
    bgY=ndi.median_filter(Y,size=9)
    dark=(Y<bgY-45)&(Y<130)&m
    sk=skeletonize(dark)
    mn=ndi.minimum_filter(Y,size=3)
    grey=sk&(mn>70)
    lab,n=ndi.label(ndi.binary_dilation(grey,iterations=1),structure=np.ones((3,3)))
    comps=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        k=int((grey[sl]&(lab[sl]==i+1)).sum())
        if k>=6: comps.append((sl[1].start,sl[0].start,sl[1].stop,sl[0].stop,k))
    res[name]=dict(skel=int(sk.sum()),grey=int(grey.sum()),comps=comps)
    print(name,'skeleton px',int(sk.sum()),'grey-core px',int(grey.sum()),'(%.1f%%)'%(100*grey.sum()/sk.sum()),'runs>=6:',len(comps))
    if name=='v17c':
        im=Image.fromarray(a.astype(np.uint8)).crop((600,0,1030,480)).resize((1290,1440),Image.NEAREST); d=ImageDraw.Draw(im)
        for x0,y0,x1,y1,k in comps:
            d.rectangle([(x0-600)*3-2,y0*3-2,(x1-600)*3+2,y1*3+2],outline=(255,0,255),width=2)
        im.save('greyink_v17c_3x.png')
        for c in sorted(comps,key=lambda c:-c[4])[:25]: print('   run x%d-%d y%d-%d n=%d'%c)
json.dump(res,open('greyink.json','w'))
