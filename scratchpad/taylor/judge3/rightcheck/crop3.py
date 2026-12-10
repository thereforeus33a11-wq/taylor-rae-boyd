import glob, os
from PIL import Image
import numpy as np
base='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
out=base+'judge3/rightcheck/'
files=sorted(glob.glob(base+'v2/n21right__*.png'))
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int)
    bg=a[5,5]; diff=np.abs(a-bg).sum(2)>40
    ys,xs=np.where(diff); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    H=y1-y0
    # knee: center x region of legs
    cy0=int(y0+0.63*H); cy1=int(y0+0.80*H)
    c=im.crop((x0,cy0,x1,cy1)); c=c.resize((c.width*2,c.height*2),Image.LANCZOS); c.save(out+f'k{i}.png')
    # butt/thigh region
    cy0=int(y0+0.40*H); cy1=int(y0+0.52*H)
    c=im.crop((x0,cy0,x1,cy1)); c=c.resize((c.width*2,c.height*2),Image.LANCZOS); c.save(out+f'b{i}.png')
