import sys, numpy as np
from PIL import Image
src=sys.argv[1]; cols=[int(v) for v in sys.argv[2].split(',')]
y0=int(sys.argv[3]); y1=int(sys.argv[4]); thr=int(sys.argv[5]) if len(sys.argv)>5 else 90
a=np.asarray(Image.open(src).convert('RGB')).astype(int)
L=(a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114)
for c in cols:
    seg=L[y0:y1,c]; ys=np.where(seg<thr)[0]+y0
    runs=[]
    for y in ys:
        if runs and y-runs[-1][1]<=2: runs[-1][1]=y
        else: runs.append([y,y])
    print(c, [(int(a),int(b)) for a,b in runs])
