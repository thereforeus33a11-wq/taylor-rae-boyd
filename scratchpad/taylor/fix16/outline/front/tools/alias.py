import numpy as np
from PIL import Image
from scipy import ndimage as ndi
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/front/census/'
for name in ['clothed','bare']:
    a=np.array(Image.open(B+name+'_v14.png').convert('RGB')).astype(float)
    lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    ink=lum<60
    light=lum>150
    mid=(~ink)&(~light)
    # hard edge: ink pixel 4-adjacent to light pixel
    hard=np.zeros_like(ink)
    soft=np.zeros_like(ink)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        sh_light=np.roll(np.roll(light,dy,0),dx,1)
        sh_mid=np.roll(np.roll(mid,dy,0),dx,1)
        hard|=ink&sh_light
        soft|=ink&sh_mid
    # aliasing score in 15x15 windows: hard/(hard+soft)
    kh=ndi.uniform_filter(hard.astype(float),15); ks=ndi.uniform_filter(soft.astype(float),15)
    score=kh/(kh+ks+1e-6)
    edge=hard|soft
    vis=(a*0.3+255*0.7).astype(np.uint8)
    ys,xs=np.nonzero(edge)
    sc=score[ys,xs]
    col=np.stack([255*np.clip(sc*1.6,0,1),255*np.clip(1-sc*1.6,0,1),np.zeros_like(sc)],1).astype(np.uint8)
    vis[ys,xs]=col
    Image.fromarray(vis).save(O+'aliasmap_%s.png'%name)
    for i,(x0,y0,x1,y1) in enumerate([(440,430,1170,1250),(440,1150,1170,1900),(440,1850,1170,2440)]):
        Image.fromarray(vis[y0:y1,x0:x1]).save(O+'aliasmap_%s_part%d.png'%(name,i))
    # list high-alias regions on the ink boundary
    hi=(score>0.55)&edge
    hi=ndi.binary_dilation(hi,iterations=3)
    l,k=ndi.label(hi); objs=ndi.find_objects(l); s=ndi.sum(hard,l,range(1,k+1))
    it=sorted([(int(v),o[1].start,o[0].start,o[1].stop,o[0].stop) for v,o in zip(s,objs) if v>=25],key=lambda t:-t[0])
    print(name,len(it))
    for t in it[:40]: print('  ',t)
