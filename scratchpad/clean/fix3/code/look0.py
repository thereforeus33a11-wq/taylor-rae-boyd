import sys; sys.path.insert(0,'code')
from z import *
F=fin(); U=up2(F); M=m2()
x0,y0,x1,y1=[2*v for v in (918,1080,978,1152)]
panel([U[y0:y1,x0:x1],M[y0:y1,x0:x1]],5,'look/navel_cur.png')
x0,y0,x1,y1=[2*v for v in (1010,478,1060,530)]
panel([U[y0:y1,x0:x1],M[y0:y1,x0:x1]],6,'look/chok_cur.png')
