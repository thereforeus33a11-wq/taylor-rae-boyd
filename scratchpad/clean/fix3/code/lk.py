import sys; sys.path.insert(0,'code')
from z import *
F=up2(fin()); M=m2(d='prev_masters'); N=np.asarray(Image.open('work/E2_MB_fix3_2x.png'))
def p(box,k,name):
    x0,y0,x1,y1=box; panel([F[y0:y1,x0:x1],M[y0:y1,x0:x1],N[y0:y1,x0:x1]],k,'look/'+name)
p((1830,2160,1958,2304),4,'n_navel4x.png')
p((1866,2168,1918,2220),8,'n_bead8x.png')
p((2030,968,2104,1044),6,'n_spike6x.png')
