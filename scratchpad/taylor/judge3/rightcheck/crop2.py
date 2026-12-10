import glob, os
from PIL import Image
import numpy as np
base='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
out=base+'judge3/rightcheck/'
files=sorted(glob.glob(base+'v2/n21right__*.png'))
regions={'head':(0.0,0.22),'torso':(0.20,0.42),'hips':(0.36,0.56),'knee':(0.52,0.70),'feet':(0.86,1.0)}
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int)
    bg=a[5,5]; diff=np.abs(a-bg).sum(2)>40
    ys,xs=np.where(diff); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    H=y1-y0
    for r,(s,e) in regions.items():
        cy0=int(y0+s*H); cy1=int(y0+e*H)
        c=im.crop((x0-10,cy0,x1+10,cy1))
        sc=2
        c=c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
        c.save(out+f'c{i}_{r}.png')
    print(i, os.path.basename(f))
