import sys
from PIL import Image
import numpy as np
f=sys.argv[1]; x0,x1,ya,yb=map(int,sys.argv[2:6]); off=int(sys.argv[6]) if len(sys.argv)>6 else 9
a=np.asarray(Image.open(f).convert('RGB')).astype(int)
L=a@[0.3,0.59,0.11]
prev=None; out=[]
for x in range(x0,x1):
    ink=None
    for y in range(ya,yb):
        if L[y,x]<70 and a[y-3,x,0]>a[y-3,x,2]+25 and L[y-3,x]>100: ink=y;break
    if ink is None: out.append((x,None)); prev=None; continue
    c=a[ink-off,x]
    out.append((x,ink,tuple(c)))
s=[]
for i,(r) in enumerate(out):
    if r[1] is None: s.append('%d:--'%r[0]); continue
    s.append('%d:%d'%(r[0],r[2][0]))
print(' '.join(s))
