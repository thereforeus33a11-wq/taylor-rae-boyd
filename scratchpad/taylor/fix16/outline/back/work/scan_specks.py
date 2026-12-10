import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import luma
stage = sys.argv[1]
for k in ("bare", "clothed"):
    b = np.asarray(Image.open(f"../../../../fix14/back/{k}_v14.png").convert("RGB")).astype(np.float32)
    c = np.asarray(Image.open(f"state/{stage}_{k}.png").convert("RGB")).astype(np.float32)
    chg = np.asarray(Image.open(f"state/{stage}_{k}_chg.png")) > 0
    Lb, Lc = luma(b), luma(c)
    # new dark specks: dark in current, small component
    for thr in (100,):
        dk = Lc < thr
        lab, n = ndi.label(dk, structure=np.ones((3, 3)))
        sizes = ndi.sum(np.ones_like(Lc), lab, np.arange(1, n + 1))
        out = []
        for j in np.nonzero(sizes <= 30)[0] + 1:
            m = lab == j
            if not chg[m].any():
                continue
            newfrac = (Lb[m] > 140).mean()
            if newfrac < 0.5:
                continue
            ys, xs = np.nonzero(m)
            out.append((int(xs.mean()), int(ys.mean()), int(m.sum()), round(float(newfrac), 2)))
        print(k, "new dark specks", len(out), out[:60])
    # new light specks inside dark line zones: light in current, dark in base, small
    lt = (Lc > 150) & (Lb < 100) & chg
    lab, n = ndi.label(lt, structure=np.ones((3, 3)))
    sizes = ndi.sum(np.ones_like(Lc), lab, np.arange(1, n + 1))
    print(k, "light-over-dark comps", n, "sizes>3:", int((sizes > 3).sum()))
