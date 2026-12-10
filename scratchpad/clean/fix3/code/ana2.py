import sys; sys.path.insert(0,'code')
from z import *
M=m2().astype(int); F=up2(fin()).astype(int)
x0,y0,x1,y1=[2*v for v in (910,1072,986,1160)]
outs=[]
for A in (M,F):
  a=A[y0:y1,x0:x1]
  g=a[...,1]; rg=a[...,0]-a[...,1]
  m=((g<185)&(rg<38)).astype(np.uint8)*255
  outs.append(np.dstack([m]*3).astype(np.uint8)); outs.append(a.astype(np.uint8))
  print(np.percentile(rg[m>0],[5,50,95]), np.percentile(g[m>0],[5,50,95]))
panel(outs,3,'look/mask.png')
