import sys
from PIL import Image
import numpy as np
src=sys.argv[1]; r=int(sys.argv[2]); pts=sys.argv[3:]
im=np.asarray(Image.open(src).convert('RGB')).astype(int)
for p in pts:
    name,xy=p.split('=') if '=' in p else (p,p)
    x,y=map(int,xy.split(','))
    patch=im[max(0,y-r):y+r+1, max(0,x-r):x+r+1].reshape(-1,3)
    m=np.median(patch,0).astype(int)
    print(f"{name:>14} ({x},{y}) #{m[0]:02X}{m[1]:02X}{m[2]:02X}  L={0.3*m[0]+0.59*m[1]+0.11*m[2]:.0f}")
