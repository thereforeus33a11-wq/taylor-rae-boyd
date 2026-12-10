import sys, glob, numpy as np
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1
w=int(sys.argv[7]) if len(sys.argv)>7 else 1
im=np.asarray(Image.open(glob.glob(U+src+'*')[0]).convert('RGB')).astype(float)
n=int(max(abs(x1-x0),abs(y1-y0)))
for i in range(0,n+1,step):
    t=i/n; x=round(x0+(x1-x0)*t); y=round(y0+(y1-y0)*t)
    if w>1:
        h=w//2
        v=im[y-h:y+h+1,x-h:x+h+1].reshape(-1,3).mean(0)
    else: v=im[y,x]
    r,g,b=v
    L=0.2126*r+0.7152*g+0.0722*b
    print(f"{x:5d} {y:5d}  #{int(r):02X}{int(g):02X}{int(b):02X}  ({int(r):3d},{int(g):3d},{int(b):3d})  L={L:5.1f} g-b={g-b:5.1f} r-g={r-g:5.1f}")
