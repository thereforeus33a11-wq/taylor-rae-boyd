import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1]
a=np.asarray(Image.open(f'{SCR}/fix14/herleft/{kind}_v14.png').convert('RGB')).astype(float)
b=np.asarray(Image.open(f'{SCR}/fix16/outline/herleft/{kind}_v16outline.png').convert('RGB')).astype(float)
m=np.asarray(Image.open(f'{SCR}/fix16/outline/herleft/{kind}_outline_change_mask.png'))>0
L=b.mean(-1)
# 1. holes: unchanged pixels mostly surrounded by changed pixels, differing from the median of changed neighbours
k=np.ones((3,3)); k[1,1]=0
nchg=ndi.convolve(m.astype(float),k,mode='constant')
cand=(~m)&(nchg>=5)
med=np.stack([ndi.median_filter(b[...,c],size=3) for c in range(3)],-1)
d=np.abs(b-med).max(-1)
holes=cand&(d>12)&(L>90)
lab,n=ndi.label(holes,np.ones((3,3)))
print('HOLES (unchanged px inside change, >12 from local median):',n)
for s in ndi.find_objects(lab):
    ys,xs=s
    print('  box',xs.start,ys.start,xs.stop-1,ys.stop-1,'val',b[ys.start,xs.start].astype(int),'med',med[ys.start,xs.start].astype(int))
# 2. seams: pairs (changed, unchanged) 4-adjacent, both non-ink (L>110), compare |b_in-b_out| with |a_in-a_out|
seam=np.zeros_like(m)
for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
    mo=np.roll(np.roll(m,dy,0),dx,1); bo=np.roll(np.roll(b,dy,0),dx,1); ao=np.roll(np.roll(a,dy,0),dx,1)
    Lo=bo.mean(-1)
    pair=m&(~mo)&(L>110)&(Lo>110)
    jb=np.abs(b-bo).max(-1); ja=np.abs(a-ao).max(-1)
    seam|=pair&(jb>ja+8)&(jb>10)
lab,n=ndi.label(ndi.binary_dilation(seam,iterations=2))
objs=[(s,(lab[s]>0).sum()) for s in ndi.find_objects(lab)]
objs=[(s,c) for s,c in objs if (seam[s]).sum()>=6]
print('SEAM clusters (>=6 px where boundary jump >v14 jump+8):',len(objs))
for s,c in sorted(objs,key=lambda t:-seam[t[0]].sum()):
    ys,xs=s
    print('  box',xs.start,ys.start,xs.stop-1,ys.stop-1,'n',int(seam[s].sum()))
