import sys; sys.path.insert(0,'code')
from z import *
M=m2().astype(int); F=up2(fin()).astype(int)
x0,y0,x1,y1=[2*v for v in (910,1072,986,1160)]
for name,A in (('M',M),('F',F)):
  a=A[y0:y1,x0:x1]
  rb=a[...,0]-a[...,2]; v=a.max(2)
  print(name)
  for y in range(0,a.shape[0],8):
    print(''.join('#' if (rb[y,x]<30 and v[y,x]<215) else ('+' if rb[y,x]<40 else '.') for x in range(0,a.shape[1],2)))
