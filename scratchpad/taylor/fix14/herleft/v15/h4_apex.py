"""her-right bare: the face lock's left edge near the parting was a soft blurred brown column with a ghost wisp beside
it; clear the wisp and redraw the edge as one crisp line that tapers in from the parting"""
from common import *
from tools15 import redraw_line, refine_centerline
HO='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/v15/w/'
im=load(HO+'h2_b.png').astype(np.float32); L=lum(im)
# ghost wisp left of the line
reg=box(899,154,909,174)&(L<206)
valid=box(893,148,912,180)&~reg&(L>=206)
im=harmonic_fill(im,reg,valid,iters=500)
P=[(907.6,116),(908.6,119),(910,124),(910.8,130),(911.3,136),(911.5,142),(911.6,148),(911.5,154),(911.2,160),(910.8,166),(910.3,172),(909.6,178),(909.0,183)]
def hw(t): return 0.35+0.85*min(t/0.85,1.0)
out=redraw_line(im,P,hw,(904,145),rmax=4.5,taper=(0,4),ink=INK)
# warm the thin upper part of the new line toward the strand brown (it fades into the parting, not a black outline)
D=np.full(L.shape,99.0)
from scipy.spatial import cKDTree
from contour import dense
Q,tt=dense(P,0.25)
bx=box(898,105,920,186)
ys,xs=np.nonzero(bx)
d,i=cKDTree(Q).query(np.stack([xs,ys],1))
t=tt[i]/tt[-1]
warm=np.clip(1-t/0.6,0,1)*(d<2.0)
brown=np.array([120,88,64],np.float32)
o=out[ys,xs]
dark=np.clip((200-lum(o[None])[0])/180,0,1)
out[ys,xs]=o+(brown-o)*(warm*dark*0.6)[:,None]
orig=load(HO+'h2_b.png').astype(np.float32)
w=np.clip((yy-114.5)/3.0,0,1)[...,None]
out=orig*(1-w)+out*w
save(out,HO+'h4_b.png')
