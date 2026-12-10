import sys
from PIL import Image
import numpy as np
# usage: edge.py img x0 x1 ya yb [step]
f=sys.argv[1]; x0,x1,ya,yb=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1
a=np.asarray(Image.open(f).convert('RGB')).astype(float)
L=a@[0.3,0.59,0.11]
def isskin(p): return p[0]>p[2]+25 and p@[0.3,0.59,0.11]>90
res=[]
for x in range(x0,x1,step):
    col=a[:,x]; 
    ink=None
    for y in range(ya,yb):
        if L[y,x]<75 and isskin(col[y-2]) and isskin(col[y-4]) and col[y+2][2]>=col[y+2][0]-10 if y+2<len(col) else False:
            ink=y;break
    if ink is None:
        for y in range(ya,yb):
            if L[y,x]<60 and isskin(col[y-3]): ink=y;break
    if ink is None: res.append((x,None));continue
    P=np.median(col[ink-7:ink-2],0)
    # find approx edge: scan up from ink-3 for big drop in lum
    T=None; edge_lo=edge_hi=None
    # projection with provisional tan: median of rows ink-45..ink-30
    T0=np.median(col[ink-45:ink-30],0)
    d=P-T0; n=d@d
    if n<300: res.append((x,'lowcontrast',ink,P,T0));continue
    fr=[(col[y]-T0)@d/n for y in range(ink-45,ink)]
    fr=np.array(fr)
    ys=np.arange(ink-45,ink)
    # edge_lo: going up from ink-3 first y where f<0.8
    i=len(fr)-3
    while i>0 and fr[i]>=0.8: i-=1
    lo=ys[i]+1
    j=i
    while j>0 and fr[j]>0.2: j-=1
    hi=ys[j]
    # refine T as median of 6 rows above hi
    T=np.median(col[hi-7:hi-1],0)
    res.append((x,ink,lo,hi,lo-hi-1,P.astype(int),T.astype(int), np.round(fr[i-12:],2)))
for r in res:
    if r[1] is None: print(r[0],'noink'); continue
    if r[1]=='lowcontrast': print(r[0],'lowcontrast ink',r[2],r[3].astype(int),r[4].astype(int)); continue
    x,ink,lo,hi,w,P,T,fr=r
    flag='  <<' if w>3 else ''
    print(x,'ink',ink,'bandtop',lo,'trans',w,'bandh',ink-lo,'P',tuple(int(v) for v in P),'T',tuple(int(v) for v in T),flag)
