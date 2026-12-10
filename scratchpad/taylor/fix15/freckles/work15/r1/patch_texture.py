"""Patch texture on the demo (r1 realism: 'even stipple', CE R 1.11-1.14, VMR 0.76; map hitting the 100 cap):
Clark-Evans R of the drawn patch-core dots, variance / mean of dot counts in 25 px cells of the core, and the
map's top values. usage: patch_texture.py view [demo dir]"""
import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
v = sys.argv[1]; DM = sys.argv[2] if len(sys.argv) > 2 else FR + "/demo"
st = json.load(open("%s/%s_stats.json" % (DM, v)))
F.V15["hand_factor"] = st["params"]["hand_factor"]; F.V15["W_crop"] = st["params"]["W_crop"]
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]; b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
D = F.as_dots(F.dots_from_json(json.load(open("%s/%s_dots.json" % (DM, v)))))
res = F.apply_view15(view, c, b, dots=D)
dens = res["dens"]
core = F.named_regions(view, res)["patch_core"]
fb = D[res["kept_bare"]]; fb = fb[fb[:, 9] == F.KIND_FRECKLE]
H, W = dens.shape
xi = np.clip(fb[:, 0].astype(int), 0, W - 1); yi = np.clip(fb[:, 1].astype(int), 0, H - 1)
xy = fb[core[yi, xi], :2].astype(np.float64)
from scipy import ndimage as ndi
per = int((core & ~ndi.binary_erosion(core)).sum())
R = F.clark_evans(xy, float(core.sum()), per)
cnt, ex = [], []
for y0 in range(0, H - 25, 25):
    for x0 in range(0, W - 25, 25):
        m = core[y0:y0 + 25, x0:x0 + 25]
        if m.mean() < 0.95:
            continue
        cnt.append(int(((xy[:, 0] >= x0) & (xy[:, 0] < x0 + 25) & (xy[:, 1] >= y0) & (xy[:, 1] < y0 + 25)).sum()))
cnt = np.array(cnt, float)
pm = dens[res["dd"]["patch_share"] >= 0.5]
print(v, "core dots %d, Clark-Evans R %s, 25 px cells %d: VMR %.2f (mean %.1f), map in the patch: p99 %.1f max %.1f, share >= 95: %.4f" % (
    len(xy), R if R is None else round(R if not isinstance(R, tuple) else R[0], 3), len(cnt), cnt.var() / max(cnt.mean(), 1e-6), cnt.mean(),
    np.percentile(pm, 99), pm.max(), float((pm >= 95).mean())))
