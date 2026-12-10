"""her-right face lock: its right edge was a heavy 3-4 px black line running parallel to (and heavier than) the
head silhouette; redraw it as a lighter tapered lock line that thickens only where it turns across the face"""
from common import *
from tools15 import redraw_line, refine_centerline
HO='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/v15/w/'
def hw(t):
    if t<0.12: return 0.45+0.6*t/0.12
    if t<0.7: return 1.0
    return 1.0+0.5*(t-0.7)/0.3
PB=[(941.0,175),(942.5,180),(944,186),(946.5,192),(948.5,198),(950.5,204),(952,210),(954,216),(956,222),(957,228),(959,234),(960,240),(961,246),(962,252),(962.5,258),(963,264),(963.5,270)]
PC=[(960,211),(960,222),(960,234),(960.5,240),(961,246),(961,252),(962,258),(962,264),(963,270)]
def hwc(t):
    if t<0.6: return 1.0
    return 1.0+0.5*(t-0.6)/0.4
for nm,P,h in [('b',PB,hw),('c',PC,hwc)]:
    im=load(HO+'h1_%s.png'%nm).astype(np.float32)
    Q=refine_centerline(im,P,search=2.5,sigma=4,thr=110)
    out=redraw_line(im,Q,h,(Q[len(Q)//2][0]-6,Q[len(Q)//2][1]),rmax=2.6,taper=(0 if nm=='c' else 3,6))
    save(out,HO+'h2_%s.png'%nm)
