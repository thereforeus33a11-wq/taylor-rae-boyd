import sys, numpy as np
from PIL import Image
src=sys.argv[1]; rows=[int(v) for v in sys.argv[2].split(',')]
x0=int(sys.argv[3]) if len(sys.argv)>3 else 0; x1=int(sys.argv[4]) if len(sys.argv)>4 else None
thr=int(sys.argv[5]) if len(sys.argv)>5 else 90
a=np.asarray(Image.open(src).convert('RGB')).astype(int)
L=(a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114)
for r in rows:
    seg=L[r,x0:x1]
    xs=np.where(seg<thr)[0]+x0
    # group runs
    runs=[];
    for x in xs:
        if runs and x-runs[-1][1]<=2: runs[-1][1]=x
        else: runs.append([x,x])
    print(r, [(a,b) for a,b in runs])
