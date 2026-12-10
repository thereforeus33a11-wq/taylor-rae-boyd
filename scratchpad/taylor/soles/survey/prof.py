import sys, numpy as np
from PIL import Image
# usage: prof.py src x0 y0 x1 y1 step r  -> samples along a line
src=sys.argv[1]; x0,y0,x1,y1,step,r=map(int,sys.argv[2:8])
a=np.asarray(Image.open(src).convert('RGB')).astype(int)
n=int(max(abs(x1-x0),abs(y1-y0))/step)+1
for i in range(n):
    t=i/(n-1) if n>1 else 0
    x=round(x0+(x1-x0)*t); y=round(y0+(y1-y0)*t)
    p=a[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
    m=np.median(p,0).astype(int)
    print(f'({x},{y}) {tuple(int(v) for v in m)}  sum={m.sum()}')
