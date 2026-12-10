import sys
from PIL import Image
import numpy as np
# for each column: find band top (first pale px above ink run), then check the 10 px above for a ramp
f=sys.argv[1]; x0,x1,ya,yb=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 2
a=np.asarray(Image.open(f).convert('RGB')).astype(float)
L=a@[0.3,0.59,0.11]
def ispale(p): 
    r,g,b=p; return r>b+25 and g/max(r,1)>=0.775 and g/max(r,1)<0.88
runs=[]
for x in range(x0,x1,step):
    col=a[:,x]
    ink=None
    for y in range(ya,yb):
        if L[y,x]<70 and ispale(col[y-3]): ink=y;break
    if ink is None: continue
    y=ink-3
    while y>ya and ispale(col[y]): y-=1
    top=y+1
    if ink-top<5: continue
    P=np.median(col[top+1:ink-2],0)
    Tfar=np.median(col[top-16:top-11],0)
    Tnear=col[top-1]; 
    d=P-Tfar; n=max(d@d,1)
    fr=[(col[yy]-Tfar)@d/n for yy in range(top-12,top)]
    ramp=sum(1 for v in fr[-10:] if v>0.12)
    dE=np.abs(col[top-6:top-1].mean(0)-Tfar).sum()
    flag=' <<halo' if ramp>=3 else ''
    print(x,'top',top,'ink',ink,'bandh',ink-top,'Tfar',tuple(int(v) for v in Tfar),'nearTop',tuple(int(v) for v in col[top-3]),'P',tuple(int(v) for v in P),'ramp_px',ramp,flag)
