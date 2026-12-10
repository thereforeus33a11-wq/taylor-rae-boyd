"""bare breast contour: the m5 redraw left it ~30% lighter than v14a's line (regression guard); restore the weight
(hw 1.68, a little lighter over the nipple) along the same centreline"""
from common import *
from breast_geo2 import nipple_curve
from contour import dense
from tools15 import draw_stroke, refine_centerline
b=load('w/m26_b.png').astype(np.float32)
P,u,_=nipple_curve(height=3.6,half=5.0,expo=0.7,puff=1.0)
pts=[tuple(p) for p in P[::8]]
Q=refine_centerline(b,pts,search=1.5,sigma=3,thr=120)
Pd,tt=dense([tuple(q) for q in Q]); Ltot=tt[-1]
tip=P[np.argmin(np.abs(u))]
tn=tt[np.argmin(np.hypot(Pd[:,0]-tip[0],Pd[:,1]-tip[1]))]/Ltot
hw=lambda t: 1.68-0.32*np.exp(-((t-tn)*Ltot/5.0)**2)
al=lambda t: min(1.0,t*Ltot/8.0, (1-t)*Ltot/3.0+0.3)
out=draw_stroke(b,[tuple(q) for q in Q],hw,lambda t:INK,al)
save(out,'w/m27_b.png')
