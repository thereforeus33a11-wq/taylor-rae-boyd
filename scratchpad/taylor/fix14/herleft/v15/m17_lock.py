"""back hair: the narrow lock's left edge as one continuous tapered dark line (was beaded), stray grey pixel removed"""
from common import *
from tools15 import *
P=[(1039.6,826),(1039.0,831),(1038.2,836),(1037.2,840),(1036.3,844),(1035.3,848),(1034.3,852),(1033.2,856),(1032.1,860),
   (1030.7,864),(1029.2,868),(1027.6,871.8),(1026.0,874.6)]
COL=np.array([48,32,28],np.float32)
for nm in ['b','c']:
    im=load('w/m16_c.png' if nm=='c' else 'w/m15_b.png')
    L=lum(im)
    # stray grey speck inside the lock
    sp=box(1033,836,1038,843)&(L>100)&(L<175)&(xx>1035)
    im=draw_stroke(im,P,lambda t: float(np.interp(t,[0,0.12,0.8,1],[0.35,0.68,0.6,0.3])),lambda t:COL,
                   lambda t: float(np.interp(t,[0,0.12,1],[0.0,0.95,0.9])))
    save(im,'w/m17_%s.png'%nm)
