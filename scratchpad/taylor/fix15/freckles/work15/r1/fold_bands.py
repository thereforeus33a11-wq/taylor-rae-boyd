"""Drawn / map by distance from the gluteal fold, above and below it, on the demo (r1 realism: herleft 'a roughly
30-40 px empty area above the fold'). usage: fold_bands.py view"""
import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
from scipy.ndimage import distance_transform_edt as edt
v = sys.argv[1]
st = json.load(open("%s/demo/%s_stats.json" % (FR, v)))
F.V15["hand_factor"] = st["params"]["hand_factor"]; F.V15["W_crop"] = st["params"]["W_crop"]
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]; b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
D = F.as_dots(F.dots_from_json(json.load(open("%s/demo/%s_dots.json" % (FR, v)))))
res = F.apply_view15(view, c, b, dots=D)
dd, dens, m = res["dd"], res["dens"], res["masks"]
fold = dd["fold"]
H, W = dens.shape
fb = D[res["kept_bare"]]; fb = fb[fb[:, 9] == F.KIND_FRECKLE]
xi = np.clip(fb[:, 0].astype(int), 0, W - 1); yi = np.clip(fb[:, 1].astype(int), 0, H - 1)
df = edt(~fold)
ys, xs = np.nonzero(fold)
# above / below: compare with the fold's y in the same column
fy = np.full(W, np.nan)
for x in np.unique(xs):
    fy[x] = ys[xs == x].mean()
Y = np.arange(H)[:, None] * np.ones((1, W))
above = Y < fy[None, :]
vis = F.freckle_visible(m) & (m["zone"] == F.Z_TAN) & ~np.isnan(fy)[None, :]
for side, sm in (("above", above), ("below", ~above)):
    row = []
    for a, b_ in ((0, 10), (10, 20), (20, 30), (30, 45), (45, 70)):
        reg = vis & sm & (df >= a) & (df < b_)
        exp = dens[reg].sum() / 2500.0
        n = int((reg[yi, xi]).sum())
        row.append("%d-%d: %d/%.0f=%.2f" % (a, b_, n, exp, n / max(exp, 1e-6)))
    print(v, side, " | ".join(row))
