import sys; sys.path.insert(0,'code')
from z import *
M=m2().astype(float); F=up2(fin()).astype(float)
L=lambda a:a@[0.299,0.587,0.114]
LF=L(F);LM=L(M)
for x in [2042,2046,2050,2055,2060,2065,2070,2074,2078,2081,2084,2087]:
  for nm,A in (('F',LF),('M',LM)):
    col=A[985:1040,x]
    print(x,nm,' '.join('%3d'%v for v in col))
