import sys, glob, os
from PIL import Image
import numpy as np
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge2/herleft_strict/'
files=sorted(glob.glob(src+'herleft__*.png'))
for f in files:
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int)
    bg=a[5,5]
    d=np.abs(a-bg).sum(2)>40
    ys,xs=np.where(d)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    tag=os.path.basename(f).replace('herleft__','').replace('.png','')
    print(tag, im.size, (x0,y0,x1,y1))
    H=y1-y0
    regions={'head':(0,0.17),'torso':(0.15,0.38),'waist':(0.33,0.52),'knee':(0.5,0.72),'feet':(0.82,1.0)}
    for k,(a0,a1) in regions.items():
        cy0=int(y0+a0*H); cy1=int(y0+a1*H)
        c=im.crop((x0-20,cy0,x1+20,cy1))
        s=2 if k!='head' else 3
        if c.width*s>2400: s=max(1,2400//c.width)
        c=c.resize((c.width*s,c.height*s),Image.LANCZOS)
        c.save(out+f'{tag}_{k}.png')
