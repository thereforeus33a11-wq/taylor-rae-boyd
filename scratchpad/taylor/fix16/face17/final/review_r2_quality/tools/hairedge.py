#!/usr/bin/env python3
"""hairedge.py: crispness of non-ink tone edges inside the hair (cream<->khaki shading), v17 vs v14, per side.
crisp = max |grad| (Sobel/8) / local range(5x5); a 1-px cel edge ~0.45-0.5, a 3-px blur ~0.2."""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
m=np.asarray(Image.open(T+'fix16/face17/final/head_mask.png'))>0
def go(p,lab):
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); Y=a@np.array([.299,.587,.114],np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    hairish=(r-b>35)&(r-b<85)&(g-b>18)&(r-g<45)&(Y>130)
    hz=ndi.binary_erosion(hairish,iterations=1)
    ink=ndi.binary_dilation(Y<100,iterations=3)
    gx=cv2.Sobel(Y,cv2.CV_32F,1,0)/8; gy=cv2.Sobel(Y,cv2.CV_32F,0,1)/8; G=np.hypot(gx,gy)
    rng=ndi.maximum_filter(Y,5)-ndi.minimum_filter(Y,5)
    edge=hz&~ink&m&(rng>=25)&(G==ndi.maximum_filter(G,3))
    c=G[edge]/rng[edge]
    out={}
    for side,xs in (('L',slice(600,800)),('R',slice(800,1030))):
        e=np.zeros_like(edge); e[:,xs]=edge[:,xs]; cc=G[e]/rng[e]
        out[side]=(int(e.sum()),float(np.median(cc)),float((cc<0.25).mean()))
    print(lab,'all n=%d median crisp %.3f  frac soft(<0.25) %.2f'%(edge.sum(),np.median(c),(c<0.25).mean()),
          ' L n=%d med %.3f soft %.2f'%out['L'],' R n=%d med %.3f soft %.2f'%out['R'])
    return edge, G/np.maximum(rng,1)
for k in ('clothed','bare'):
    go(T+f'fix16/face17/final/{k}_v17face.png','v17 '+k)
    go(T+f'fix14/front/{k}_v14.png','v14 '+k)
