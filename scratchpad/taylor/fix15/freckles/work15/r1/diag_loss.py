import sys, json, numpy as np, time
sys.dont_write_bytecode = True
FR = sys.argv[1]
sys.path.insert(0, FR)
import freckles15 as F
vname = sys.argv[2]
IN = FR + "/demo/in/"
view = F.load_view(vname)
c = F.load_rgb(IN + vname + "_clothed.png")[..., :3]; b = F.load_rgb(IN + vname + "_bare.png")[..., :3]
t0 = time.time()
masks = F.view_masks15(c, b, view)
dd = F.density15(view, masks)
print("masks+density %.1fs" % (time.time() - t0))
seed = int(view.get("seed", 15000))
D0 = F.sample_field(dd, masks, seed)
D1, tidy = F.tidy15(D0, dd, masks, view, seed)
print("tidy", tidy)
res = F.apply_pair15(c, b, D1, masks)
kb = res["kept_bare"]
D2 = D1[kb]
H, W = masks["zone"].shape
key, names = F.zone_keys(view, dd, masks)
vis = F.freckle_visible(masks)
sil = masks["sil_dist"]
def cnt(D, m):
    xi = np.clip(D[:, 0].astype(int), 0, W - 1); yi = np.clip(D[:, 1].astype(int), 0, H - 1)
    return int(m[yi, xi].sum())
dens = dd["dens"]
rows = []
for k, nm in enumerate(names):
    m = (key == k) & vis
    a = m.sum()
    if a < 5000: continue
    exp = dens[m].sum() / F.WIN_AREA
    rows.append((nm, a, exp, cnt(D0, m), cnt(D1, m), cnt(D2, m)))
print("%-28s %7s %7s %6s %6s %6s" % ("zone", "area", "exp", "samp", "tidy", "drawn"))
for r in sorted(rows):
    print("%-28s %7d %7.1f %6d %6d %6d  %.2f %.2f %.2f" % (r + (r[3] / max(r[2], 1), r[4] / max(r[2], 1), r[5] / max(r[2], 1))))
# by distance to silhouette
print("by silhouette distance (all freckle-visible TAN/TEE):")
for lo, hi in [(0, 5), (5, 10), (10, 15), (15, 20), (20, 30), (30, 50), (50, 1e9)]:
    m = vis & (sil >= lo) & (sil < hi)
    exp = dens[m].sum() / F.WIN_AREA
    print("  %3d-%4d exp %7.1f samp %5d tidy %5d drawn %5d  ratio %.2f %.2f %.2f" % (lo, min(hi, 9999), exp, cnt(D0, m), cnt(D1, m), cnt(D2, m), cnt(D0, m) / max(exp, 1), cnt(D1, m) / max(exp, 1), cnt(D2, m) / max(exp, 1)))
# where are the non-visible skin holes? body skin not vis
