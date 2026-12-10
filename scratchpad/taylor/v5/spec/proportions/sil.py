import sys, numpy as np
from PIL import Image
src=sys.argv[1]; rows=[int(v) for v in sys.argv[2].split(',')]
a=np.asarray(Image.open(src).convert('RGB')).astype(int)
bg=np.array([203,203,203])
m=(np.abs(a-bg).sum(-1)>18)
for r in rows:
    xs=np.where(m[r])[0]
    runs=[]
    for x in xs:
        if runs and x-runs[-1][1]<=3: runs[-1][1]=x
        else: runs.append([x,x])
    runs=[(int(p),int(q),int(q-p+1)) for p,q in runs if q-p>=3]
    print(r, runs)
