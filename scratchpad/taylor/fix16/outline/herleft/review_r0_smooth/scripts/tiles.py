import sys, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HL=SCR+'/fix16/outline/herleft'
R=HL+'/review_r0_smooth'
kind=sys.argv[1]
which=sys.argv[2] if len(sys.argv)>2 else 'v16'
T=100; S=4
v14=Image.open(f'{SCR}/fix14/herleft/{kind}_v14.png').convert('RGB')
v16=Image.open(f'{HL}/{kind}_v16outline.png').convert('RGB')
img = v16 if which=='v16' else v14
a=np.asarray(v16).astype(int)
lum=a.mean(-1)
sil=np.asarray(Image.open(f'{HL}/{kind}_silhouette_mask.png'))>0
edge=sil ^ ndi.binary_erosion(sil)
ink=lum<90
chg=np.asarray(Image.open(f'{HL}/{kind}_outline_change_mask.png'))>0
tiles=[]
for y0 in range(453, 2420, T):
    for x0 in range(620, 1130, T):
        sl=(slice(y0,y0+T),slice(x0,x0+T))
        if edge[sl].sum()>5 or ink[sl].sum()>40 or chg[sl].sum()>0:
            tiles.append((x0,y0))
print(len(tiles))
per=6; cols=3
out=[]
for si in range(0,len(tiles),per):
    grp=tiles[si:si+per]
    rows=(len(grp)+cols-1)//cols
    W=cols*(T*S+6); H=rows*(T*S+18)
    sh=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(sh)
    for i,(x0,y0) in enumerate(grp):
        c=img.crop((x0,y0,x0+T,y0+T)).resize((T*S,T*S),Image.NEAREST)
        px=(i%cols)*(T*S+6); py=(i//cols)*(T*S+18)
        sh.paste(c,(px,py+18))
        d.text((px+2,py+3),f'{kind} {which} box {x0},{y0},{x0+T},{y0+T}',fill=(0,0,0))
        # tick marks every 10 px
        for t in range(0,T,10):
            d.line([(px+t*S,py+18),(px+t*S,py+22)],fill=(255,0,0))
            d.line([(px,py+18+t*S),(px+4,py+18+t*S)],fill=(255,0,0))
    fn=f'{R}/crops/{kind}_{which}_s{si//per:02d}.png'
    sh.save(fn); out.append((fn,grp))
json.dump(out,open(f'{R}/crops/{kind}_{which}_index.json','w'))
for fn,g in out: print(fn.split('/')[-1],g)
