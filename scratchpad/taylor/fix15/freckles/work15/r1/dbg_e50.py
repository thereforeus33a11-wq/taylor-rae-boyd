import sys, os, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F, check_repaint15 as CR
v, tag, mede = sys.argv[1], sys.argv[2], float(sys.argv[3])
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]; b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
c2 = F.load_rgb(os.environ.get("RPD", FR + "/demo/repaint") + "/%s_%s_clothed.png" % (v, tag))[..., :3]; b2 = F.load_rgb(os.environ.get("RPD", FR + "/demo/repaint") + "/%s_%s_bare.png" % (v, tag))[..., :3]
pt = CR.paint_targets(view, c, b, mede)
m1 = F.view_masks15(c2, b2, view)
z1 = m1["zone"]
body = pt["skin"] & m1["body_b"]
sdt = pt["sd_tee"]
t_tee = body & (pt["a_tee"] <= 0.05) & (sdt <= -8) & (pt["a_den"] >= 0.95)
miss = t_tee & (z1 != F.Z_TEE)
print("truth", int(t_tee.sum()), "miss", int(miss.sum()), {F.ZONE_NAMES[k]: int(((z1 == k) & miss).sum()) for k in np.unique(z1[miss])})
print("levels", m1["levels"], "thr", m1["thr"])
print("sd_tee of misses p10/50/90", np.percentile(sdt[miss], [10, 50, 90]).round(1) if miss.any() else None)
n, lab, st, cen = __import__("cv2").connectedComponentsWithStats(miss.astype(np.uint8), 8)
big = sorted(range(1, n), key=lambda i: -st[i, 4])[:8]
for i in big: print("  comp", st[i].tolist(), "centre", cen[i].round(0).tolist())
seg = m1.get("parts")
