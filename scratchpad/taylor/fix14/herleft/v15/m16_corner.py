"""clothed: shorts' top-back corner by the forearm (grey jag) and the forearm's outline over the denim (ticks)"""
from common import *
from tools15 import *
from contour import redraw_contour
c=load('w/m15_c.png')
# forearm outline over the denim: two-sided, skin left, denim right
F=[(932.6,998),(931.4,1006),(930.2,1014),(929.3,1022),(928.3,1030),(927.2,1038),(926.0,1046),(925.0,1054),(924.4,1060)]
Q=refine_centerline(c,F,search=2.0,sigma=6.0,thr=90)
ctrl=[tuple(q) for q in Q[::6]]+[tuple(Q[-1])]
c=redraw_line(c,ctrl,1.55,(915,1030),rmax=3.2,taper=(5,5))
# shorts' rear-top outline from the forearm to where it was already redrawn
S=[(934.6,994.6),(937.5,996.6),(940.5,998.9),(943.4,1001.4),(946.0,1003.8),(948.6,1006.0),(951.2,1008.2),(953.8,1010.4)]
Q=refine_centerline(c,S,search=1.5,sigma=4.0,thr=90)
ctrl=[tuple(q) for q in Q[::5]]+[tuple(Q[-1])]
r=redraw_contour(c,ctrl,1.9,inside_pt=(940,1020),ref_frac=(0.6,1.0),rmax=4.5,taper=(0,6),rim=False,log=False)
keep=(xx<935.5)&(yy<998)       # never touch the forearm's own line
r[keep]=c[keep]
save(r,'w/m16_c.png')
L=lum(r); sat=r.max(2)-r.min(2)
g=box(935,983,942,994)&(L>40)&(L<198)&(sat<25)&(yy<993-0.0*xx)
# only pixels above the shorts' line (line at y~994.6+0.7*(x-934.6))
g&=(yy<994.6+0.75*(xx-934.6)-1.6)
r[g]=np.array([201,201,202],np.float32)
sp=box(928,1042,935,1053)&(L<95)&(xx>=929)
den=harmonic_fill(r,sp,box(926,1038,940,1058)&~sp&(L>95),iters=300)
r[sp]=den[sp]
print('grey px',g.sum(),'speck px',sp.sum())
save(r,'w/m16_c.png')
