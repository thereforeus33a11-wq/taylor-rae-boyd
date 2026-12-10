"""Drawn / map of the butt patch by distance from the silhouette (r1 realism: empty strip along the outline)."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
F.V15["hand_factor"] = 1.4
v, dots_p = sys.argv[1], sys.argv[2]
cin = sys.argv[3] if len(sys.argv) > 3 else FR + "/demo/in/%s_clothed.png" % v
bin_ = sys.argv[4] if len(sys.argv) > 4 else FR + "/demo/in/%s_bare.png" % v
view = F.load_view(v)
c = F.load_rgb(cin)[..., :3]; b = F.load_rgb(bin_)[..., :3]
D = F.as_dots(F.dots_from_json(json.load(open(dots_p))))
res = F.apply_view15(view, c, b, dots=D)
m, dd, dens = res["masks"], res["dd"], res["dens"]
vis = F.freckle_visible(m)
kb = res["kept_bare"]; fb = D[kb]; fb = fb[fb[:, 9] == F.KIND_FRECKLE]
H, W = dens.shape
xi = np.clip(fb[:, 0].astype(int), 0, W - 1); yi = np.clip(fb[:, 1].astype(int), 0, H - 1)
sil = m["sil_dist"]
ps = dd["patch_share"]
for nm, reg in (("patch(share>=0.5)", ps >= 0.5), ("all TAN", m["zone"] == F.Z_TAN)):
    row = []
    for lo, hi in ((0, 10), (10, 20), (20, 30), (30, 60), (60, 1e9)):
        mk = vis & reg & (sil >= lo) & (sil < hi)
        e = float(dens[mk].sum()) / 2500
        n = int(mk[yi, xi].sum())
        row.append("%d-%s: %d/%.0f=%.2f" % (lo, "inf" if hi > 1e8 else int(hi), n, e, n / max(e, 1e-6)))
    mk = vis & reg & (sil < 30)
    e = float(dens[mk].sum()) / 2500; n = int(mk[yi, xi].sum())
    print(v, nm, "| <30 px: %.2f |" % (n / max(e, 1e-6)), " ".join(row))
