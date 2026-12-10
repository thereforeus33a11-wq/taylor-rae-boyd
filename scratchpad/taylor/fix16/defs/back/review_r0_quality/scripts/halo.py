import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for k in ('bare','clothed'):
    b=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGB')).astype(float)
    c=np.array(Image.open(f'{T}/fix16/defs/back/{k}_v16defs.png').convert('RGB')).astype(float)
    L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    lb,lc=L(b),L(c); rel=(lb-lc)/np.maximum(lb,1)
    skin=np.array(Image.open(f'{T}/fix16/defs/tools/masks/back_{k}_skin.png'))>0
    dark=lb<90
    # fringe: non-dark pixels within 1 px of dark ink
    fr=ndi.binary_dilation(dark,iterations=1)&~dark
    # 'away' value: max relative drop within 2..4 px of the fringe pixel, among non-dark pixels
    away=ndi.maximum_filter(np.where(~dark & ~ndi.binary_dilation(dark,iterations=1),rel,0),size=7)
    cand=fr&(away>0.08)
    bad=cand&(rel<0.4*away)&((lc-0)>0)
    # require the fringe pixel to be lighter than its shaded neighbour
    lab,n=ndi.label(ndi.binary_dilation(bad,iterations=2))
    print(k,'fringe pixels next to shading',cand.sum(),'under-shaded fringe',bad.sum())
    for sl in ndi.find_objects(lab):
        m=bad[sl]
        if m.sum()<4: continue
        ys,xs=np.nonzero(m)
        print('   x%d-%d y%d-%d n=%d  fringe rel drop med %.3f vs away %.3f'%(sl[1].start,sl[1].stop,sl[0].start,sl[0].stop,m.sum(),np.median(rel[sl][m]),np.median(away[sl][m])))
