import numpy as np, sys
from PIL import Image
for p in sys.argv[1:]:
    im=np.asarray(Image.open(p).convert('RGB')).astype(int)
    L=(im@[299,587,114])//1000
    print(p.split('/')[-1])
    print(' y   L_ink  R_ink  dL  dR  dR-dL  centre')
    for y in range(90,450,10):
        row=L[y]
        # outer black outline: first pixel with luma<60 scanning inward from far out
        l=next((x for x in range(560,800) if row[x]<60),None)
        r=next((x for x in range(1040,800,-1) if row[x]<60),None)
        if l and r: print(f'{y:4d} {l:5d} {r:5d} {800-l:4d} {r-800:4d} {r-800-(800-l):5d} {(l+r)/2:7.1f}')
