import numpy as np, sys
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
L=im@[0.299,0.587,0.114]
def first_ink(y, x0, step, thr=70, maxn=140):
    x=x0
    for i in range(maxn):
        if L[y,x]<thr and L[y,x+step]<thr: return x
        x+=step
    return None
print('y  R_edge(dist)  L_edge(dist)  diff')
for y in range(282,410,4):
    r=first_ink(y,805 if y>335 else 815,1)
    l=first_ink(y,795 if y>335 else 785,-1)
    print(y, r, (r-800) if r else None, l, (800-l) if l else None, ((r-800)-(800-l)) if (r and l) else None)
