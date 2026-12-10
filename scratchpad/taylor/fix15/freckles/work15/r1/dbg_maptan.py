import sys, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F, check_repaint15 as CR
v, tag, mede = sys.argv[1], sys.argv[2], float(sys.argv[3])
F.V15["hand_factor"] = 1.4
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]; b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
c2 = F.load_rgb(FR + "/demo/repaint/%s_%s_clothed.png" % (v, tag))[..., :3]; b2 = F.load_rgb(FR + "/demo/repaint/%s_%s_bare.png" % (v, tag))[..., :3]
pt = CR.paint_targets(view, c, b, mede)
m0 = F.view_masks15(c, b, view); m1 = F.view_masks15(c2, b2, view)
d0 = F.density15(view, m0); d1 = F.density15(view, m1)
body = pt["skin"] & m1["body_b"]
t_tan = body & (pt["a_tee"] >= 0.95) & (pt["a_den"] >= 0.95) & (pt["sd_tee"] >= 6) & (pt["sd_den"] >= 6)
no_patch = (d0["patch_share"] < 0.05) & (d1["patch_share"] < 0.05)
beyond = (d0["g_tee"] >= 0.99) & (d0["g_den"] >= 0.99) & (d1["g_tee"] >= 0.99) & (d1["g_den"] >= 0.99)
m = t_tan & beyond & no_patch
a0, a1 = d0["dens_smooth"], d1["dens_smooth"]
print("region px", int(m.sum()), "mean clean %.3f rp %.3f ratio %.3f" % (a0[m].mean(), a1[m].mean(), a1[m].mean() / a0[m].mean()))
diff = (a1 - a0) * m
print("total excess (map units*px)/2500 = dots:", round(float(diff.sum()) / 2500, 1), "of", round(float(a0[m].sum()) / 2500, 1))
print("zones differ in region:", int(((m0["zone"] != m1["zone"]) & m).sum()))
seg = d1["parts"]["seg"] if "parts" in d1 else None
import cv2
big = np.abs(diff) > 0.5
print("px with |diff|>0.5:", int(big.sum()))
ys, xs = np.nonzero(big)
if len(ys):
    H, W = big.shape
    # by 100 px tiles
    t = {}
    for y, x in zip(ys, xs):
        k = (y // 100 * 100, x // 100 * 100); t[k] = t.get(k, 0) + float(diff[y, x])
    for k, val in sorted(t.items(), key=lambda kv: -abs(kv[1]))[:10]: print("  tile", k, "excess dots %.2f" % (val / 2500))
for nm in ("F_tan",):
    if nm in d0:
        print(nm, "mean in region clean %.3f rp %.3f" % (d0[nm][m].mean(), d1[nm][m].mean()))
print("sil_dist differ", int(((m0["sil_dist"] != m1["sil_dist"]) & m).sum()))
print("hand? zone keys etc")
zz = (m0["zone"] != m1["zone"]) & m
print("zone pairs (clean->rp):", {(F.ZONE_NAMES[a], F.ZONE_NAMES[b_]): int(((m0["zone"] == a) & (m1["zone"] == b_) & zz).sum()) for a in range(5) for b_ in range(5) if ((m0["zone"] == a) & (m1["zone"] == b_) & zz).any()})
fd = (np.abs(d1["F_tan"] - d0["F_tan"]) > 0.5) & m
print("F_tan differs px", int(fd.sum()))
p0, p1 = d0["parts"], d1["parts"]
for k in p0:
    if isinstance(p0[k], np.ndarray) and p0[k].shape == m.shape:
        print("  parts", k, "differs px in region", int(((p0[k] != p1[k]) & m).sum()))
ys, xs = np.nonzero(fd)
if len(ys): print("  F_tan diff bbox", ys.min(), ys.max(), xs.min(), xs.max())
out = (b2 // 2).copy(); out[zz] = (255, 0, 0); out[fd & ~zz] = (255, 255, 0)
F.save_rgb(out, FR + "/work15/r1/dbg_maptan_%s.png" % v)
