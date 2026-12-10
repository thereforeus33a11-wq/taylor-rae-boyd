import numpy as np, sys, json
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1]
a=np.array(Image.open(f'{SCR}/fix14/front/{kind}_v14.png').convert('RGB')).astype(float)
b=np.array(Image.open(f'{SCR}/fix16/outline/front/{kind}_v16outline.png').convert('RGB')).astype(float)
chg=np.array(Image.open(f'{SCR}/fix16/outline/front/{kind}_outline_change_mask.png'))>0
prot=np.array(Image.open(f'{SCR}/fix16/outline/tools/masks/protect_front_{kind}.png'))>0
def resid(im):
    med=np.stack([ndi.median_filter(im[...,c],size=7) for c in range(3)],-1)
    return np.abs(im-med).max(-1), med
L=b.mean(-1)
ink=ndi.binary_dilation(L<110,iterations=2)
rb,_=resid(b); ra,_=resid(a)
zone=ndi.binary_dilation(chg,iterations=8)&~prot&~ink
cand=(rb>16)&zone
lab,n=ndi.label(ndi.binary_dilation(cand,iterations=1))
out=[]
for i,s in enumerate(ndi.find_objects(lab)):
    m=(lab[s]==i+1)&cand[s]
    px=int(m.sum())
    if px<2: continue
    ys,xs=np.nonzero(m)
    cy=int(ys.mean())+s[0].start; cx=int(xs.mean())+s[1].start
    vb=float(rb[s][m].max()); va=float(ra[s][m].max())
    changed=bool(chg[s][m].any())
    out.append(dict(x0=s[1].start,y0=s[0].start,x1=s[1].stop,y1=s[0].stop,px=px,rb=round(vb,1),ra=round(va,1),changed=changed,col=[int(v) for v in b[cy,cx]]))
out.sort(key=lambda d:-d['px']*d['rb'])
json.dump(out,open(f'{SCR}/fix16/outline/front/review_r0_hunt/work/specks_{kind}.json','w'),indent=0)
print(kind,len(out))
for d in out[:45]: print(d)
