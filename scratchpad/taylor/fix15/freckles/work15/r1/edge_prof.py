import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = sys.argv[1]; sys.path.insert(0, FR)
import freckles15 as F
vname = sys.argv[2]; x0, y0, x1, y1 = map(int, sys.argv[3:7])
nd = int(sys.argv[7]) if len(sys.argv) > 7 else 6
IN = FR + "/demo/in/"
view = F.load_view(vname)
c = F.load_rgb(IN + vname + "_clothed.png")[..., :3]; b = F.load_rgb(IN + vname + "_bare.png")[..., :3]
masks = F.view_masks15(c, b, view)
dd = F.density15(view, masks)
H, W = masks["zone"].shape
box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
vis = F.freckle_visible(masks) & box
sil = masks["sil_dist"]
bands = [(0, 12), (12, 16), (16, 20), (20, 25), (25, 30), (30, 40), (40, 60), (60, 100)]
tot = np.zeros(len(bands)); samp = np.zeros(len(bands))
for so in range(nd):
    res = F.apply_view15(view, c, b, masks=masks, seed_offset=so)
    D = res["dots"][res["kept_bare"]]; D = D[D[:, 9] == 0]
    xi = np.clip(D[:, 0].astype(int), 0, W - 1); yi = np.clip(D[:, 1].astype(int), 0, H - 1)
    for k, (lo, hi) in enumerate(bands):
        m = vis & (sil >= lo) & (sil < hi)
        tot[k] += m[yi, xi].sum()
for k, (lo, hi) in enumerate(bands):
    m = vis & (sil >= lo) & (sil < hi)
    if m.sum() < 50: continue
    exp = dd["dens"][m].sum() / F.WIN_AREA
    print("sil %3d-%3d px %6d map %.1f exp/draw %.1f drawn %.1f ratio %.2f" % (lo, hi, m.sum(), dd["dens"][m].mean(), exp, tot[k] / nd, tot[k] / nd / max(exp, 1e-6)))
