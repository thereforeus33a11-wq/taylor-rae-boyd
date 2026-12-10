import sys, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, ".")
import freckles14 as F
from tune import load
view, cc, cb, masks = load("back")
shape = cb.shape[:2]
regs = F.view_regions(view, shape, masks)
for name, flip in (("butt_herleft", False), ("butt_herright", True)):
    d = F.area_density(view["areas"][name], shape)
    m = regs[name + ":crescent"] & masks["vis_clothed"]
    ys, xs = np.nonzero(m)
    xm = 1662 - xs if flip else xs
    out = []
    for x0 in range(590, 800, 20):
        s = (xm >= x0) & (xm < x0 + 20)
        if s.sum():
            out.append("%d:%.0f(n%d,y%.0f)" % (x0, d[ys[s], xs[s]].mean(), s.sum(), ys[s].mean()))
    print(name, " ".join(out))
