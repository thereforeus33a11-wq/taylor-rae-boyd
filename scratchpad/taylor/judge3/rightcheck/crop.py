import sys, glob, os
from PIL import Image
import numpy as np
base='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
out=base+'judge3/rightcheck/'
files=sorted(glob.glob(base+'v2/n21right__*.png'))
for f in files:
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int)
    bg=a[5,5]
    diff=np.abs(a-bg).sum(2)>40
    ys,xs=np.where(diff)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    print(os.path.basename(f), im.size, 'bbox',x0,y0,x1,y1)
