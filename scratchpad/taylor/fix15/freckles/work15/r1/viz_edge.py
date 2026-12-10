import sys, json, numpy as np, cv2
sys.dont_write_bytecode = True
FR = sys.argv[1]; sys.path.insert(0, FR)
import freckles15 as F
vname, x0, y0, x1, y1, k, out = sys.argv[2], *map(int, sys.argv[3:8]), sys.argv[8]
IN = FR + "/demo/in/"
view = F.load_view(vname)
c = F.load_rgb(IN + vname + "_clothed.png")[..., :3]; b = F.load_rgb(IN + vname + "_bare.png")[..., :3]
masks = F.view_masks15(c, b, view)
dd = F.density15(view, masks)
outb = F.load_rgb(FR + "/demo/%s_bare_v15demo.png" % vname)[..., :3]
vis = F.freckle_visible(masks)
ko = F.keepout_mask(vis)
sub = outb[y0:y1, x0:x1].astype(np.float32)
ov = sub.copy()
# tint: non-visible skin-ish (body but not vis) red, keepout band yellow
nv = masks["fg"][y0:y1, x0:x1] & ~vis[y0:y1, x0:x1]
kb = ko[y0:y1, x0:x1] & vis[y0:y1, x0:x1]
ov[nv] = ov[nv] * 0.5 + np.array([255, 0, 0]) * 0.5
ov[kb] = ov[kb] * 0.6 + np.array([255, 230, 0]) * 0.4
sil = masks["sil_dist"][y0:y1, x0:x1]
d = dd["dens"][y0:y1, x0:x1]
big = cv2.resize(np.concatenate([sub, ov], 1).astype(np.uint8), None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
F.save_rgb(big, out)
# density profile vs sil distance in the box
for lo, hi in [(0,4),(4,8),(8,12),(12,16),(16,20),(20,25),(25,30),(30,40),(40,60)]:
    m = (sil >= lo) & (sil < hi)
    v = vis[y0:y1, x0:x1] & m
    print("sil %2d-%2d: px %5d vis %.2f keepout-of-vis %.2f map(vis) %.1f" % (lo, hi, m.sum(), v.sum() / max(m.sum(), 1), (kb & m).sum() / max(v.sum(), 1), d[v].mean() if v.any() else 0))
