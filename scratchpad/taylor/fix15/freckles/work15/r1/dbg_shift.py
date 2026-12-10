import sys, os, numpy as np, cv2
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
sdt, sdd, et = pt["sd_tee"], pt["sd_den"], pt["e_target"]
near_edge = (np.abs(sdt) < 60) | (np.abs(sdd) < 60)
reg = body & near_edge & (np.abs(sdt) < 60)
tool = (z1 == F.Z_TEE) & reg; tru = (et < 0.5 * (mede + 1.0)) & reg
print("shift", CR.shift_px(z1 == F.Z_TEE, et < 0.5 * (mede + 1.0), reg))
fp = tool & ~tru; fn = tru & ~tool
print("tool TEE not truth", int(fp.sum()), "truth not TEE", int(fn.sum()), "zones of fn", {F.ZONE_NAMES[k]: int(((z1 == k) & fn).sum()) for k in np.unique(z1[fn])})
for nm, mm in (("fp", fp), ("fn", fn)):
    n, lab, st, cen = cv2.connectedComponentsWithStats(mm.astype(np.uint8), 8)
    big = sorted(range(1, n), key=lambda i: -st[i, 4])[:6]
    for i in big: print("  ", nm, st[i].tolist(), "centre", cen[i].round(0).tolist(), "sdt med %.1f" % np.median(sdt[lab == i]))
o = (b2 // 2).copy(); o[fp] = (255, 0, 0); o[fn] = (0, 255, 255); o[tool & tru] = (0, 0, 255)
F.save_rgb(o, FR + "/work15/r1/dbg_shift_%s_%s.png" % (v, tag))
