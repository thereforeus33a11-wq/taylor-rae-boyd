import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HR=SCR+'/fix16/outline/herright'
kind=sys.argv[1]
b=np.array(Image.open(f'{HR}/{kind}_v16outline.png').convert('RGB')).astype(float)
a=np.array(Image.open(f'{SCR}/fix14/herright/{kind}_v14.png').convert('RGB')).astype(float)
m=np.array(Image.open(f'{HR}/{kind}_outline_change_mask.png'))>0
def lum(x): return 0.299*x[...,0]+0.587*x[...,1]+0.114*x[...,2]
def dots(img):
    L=lum(img)
    med=ndi.median_filter(L,size=11)
    d=med-L
    ink=ndi.binary_dilation(L<90,iterations=3)
    cand=(d>14)&~ink
    lab,n=ndi.label(cand)
    sl=ndi.find_objects(lab)
    res=[]
    for i,s in enumerate(sl):
        comp=lab[s]==i+1
        area=comp.sum()
        if 3<=area<=40:
            ys,xs=np.nonzero(comp)
            res.append((s[0].start+ys.mean(),s[1].start+xs.mean(),area,d[s][comp].max()))
    return res,cand
da,ca=dots(a); db,cb=dots(b)
mm=ndi.binary_dilation(m,iterations=2)
print('v14 dots in change zone that vanish in v16:')
for y,x,ar,dd in da:
    yi,xi=int(round(y)),int(round(x))
    if mm[yi,xi] and not cb[max(0,yi-2):yi+3,max(0,xi-2):xi+3].any():
        print('  y=%d x=%d area=%d depth=%.0f'%(yi,xi,ar,dd))
print('v16 dots in change zone that are new:')
for y,x,ar,dd in db:
    yi,xi=int(round(y)),int(round(x))
    if mm[yi,xi] and not ca[max(0,yi-2):yi+3,max(0,xi-2):xi+3].any():
        print('  y=%d x=%d area=%d depth=%.0f'%(yi,xi,ar,dd))
