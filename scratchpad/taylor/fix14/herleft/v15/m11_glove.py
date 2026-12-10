"""clothed glove: smooth crisp outlines (thumb-side front edge, back edge by the shorts), stray specks removed"""
from common import *
from tools15 import *
c=load('w/m10_c.png')
G1=[(859.5,1096),(856,1104),(851.5,1114),(846.5,1126),(842,1138),(838.5,1150),(835.8,1161),(834.6,1170),(834.4,1180),(834.7,1192),(835.5,1202)]
G2=[(932.9,1102),(932.2,1108),(932.2,1114),(932.7,1120),(933.6,1126),(934.9,1132),(936.4,1139),(938.0,1146),(939.4,1153),(940.6,1160)]
for nm,G,pa,srch,rm,th in [('G1',G1,(860,1150),3.0,4.5,130),('G2',G2,(925,1120),1.5,6.5,70)]:
    Q=refine_centerline(c,G,search=srch,sigma=6.0,thr=th)
    ctrl=[tuple(q) for q in Q[::6]]+[tuple(Q[-1])]
    w=ink_width(c,ctrl)
    print(nm,'ink width',w,'ctrl',np.round(np.array(ctrl),1).tolist()[:4])
    c=redraw_line(c,ctrl,1.6,pa,rmax=rm,taper=(4,5))
save(c,'w/m11_c.png')
