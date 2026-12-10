import sys, glob, os
from PIL import Image
import numpy as np
base='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
out=base+'judge3/left_likeness/'
files=[base+'v3/FRONT_N21.png']+sorted(glob.glob(base+'v2/n21left__*.png'))
for f in files:
    im=Image.open(f).convert('RGB')
    a=np.asarray(im).astype(int)
    bg=a[5,5]
    d=np.abs(a-bg).sum(2)>40
    ys,xs=np.where(d)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    H=y1-y0
    name=os.path.basename(f).replace('n21left__','').replace('.png','')
    print(name, im.size, 'bbox',x0,y0,x1,y1,'H',H, 'W',x1-x0)
    # sections by fraction of height
    secs={'head':(0.0,0.2),'torso':(0.18,0.42),'hips':(0.36,0.58),'knee':(0.55,0.75),'feet':(0.85,1.0)}
    for k,(a0,a1) in secs.items():
        cy0=int(y0+a0*H); cy1=int(y0+a1*H)
        c=im.crop((max(0,x0-20),cy0,min(im.width,x1+20),cy1))
        s=2 if k!='head' else 2
        c=c.resize((c.width*s,c.height*s),Image.LANCZOS)
        c.save(out+f'{name}_{k}.png')
