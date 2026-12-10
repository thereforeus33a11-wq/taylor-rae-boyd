import sys, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F, check_repaint15 as CR
RV = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_tool"
v, sub = sys.argv[1], sys.argv[2]
view = F.load_view(v)
F.V15["hand_factor"] = 1.4
c = F.load_rgb(RV + "/in/%s_clothed_clean.png" % v)[..., :3]; b = F.load_rgb(RV + "/in/%s_bare_clean.png" % v)[..., :3]
c2 = F.load_rgb(RV + "/%s/%s_clothed_rp.png" % (sub, v))[..., :3]; b2 = F.load_rgb(RV + "/%s/%s_bare_rp.png" % (sub, v))[..., :3]
pt = CR.paint_targets(view, c, b, 0.4)
m1 = F.view_masks15(c2, b2, view)
z1 = m1["zone"]
body = pt["skin"] & m1["body_b"]
t_tee = body & (pt["sd_tee"] <= -30)
din = np.load(RV + "/%s/%s_rp_din.npy" % (sub, v))
tee_rv = np.load(RV + "/%s/%s_rp_tee.npy" % (sub, v))
miss = t_tee & (z1 != F.Z_TEE)
print(v, sub, "truth tee", int(t_tee.sum()), "miss", int(miss.sum()), "miss zones", {F.ZONE_NAMES.get(k, k): int(((z1 == k) & miss).sum()) for k in np.unique(z1[miss])})
print("  miss in reviewer tee region", int((miss & tee_rv).sum()), "not in reviewer tee (never repainted)", int((miss & ~tee_rv).sum()))
d = din[miss & tee_rv]
if len(d): print("  reviewer d_in (px from the old tan line) of misses: p10/50/90", np.percentile(d, [10, 50, 90]).round(1))
d = din[t_tee & tee_rv & (z1 == F.Z_TEE)]
if len(d): print("  d_in of hits p10/50/90", np.percentile(d, [10, 50, 90]).round(1))
# where are the misses that were never repainted: what colour / e?
E = m1.get("e")
ys, xs = np.nonzero(miss & ~tee_rv)
if len(ys): print("  never-repainted misses bbox y", ys.min(), ys.max(), "x", xs.min(), xs.max())
out = np.zeros(b.shape, np.uint8); out[..., :] = b2 // 2
out[miss & tee_rv] = (255, 0, 0); out[miss & ~tee_rv] = (255, 255, 0); out[t_tee & (z1 == F.Z_TEE)] = (0, 120, 255)
F.save_rgb(out, FR + "/work15/r1/dbg_rvtee_%s_%s.png" % (v, sub))
# margin from the clean pair's own tan too
r0 = F.apply_view15(view, c, b); r1 = F.apply_view15(view, c2, b2)
z0 = r0["masks"]["zone"]
dtan0 = F.edt(z0 == F.Z_TAN)
for mg in (0, 30, 45):
    tt = t_tee & (dtan0 >= mg)
    f = float((z1[tt] == F.Z_TEE).mean()) if tt.any() else None
    d0, d1 = r0["dd"]["dens_smooth"], r1["dd"]["dens_smooth"]
    print("  margin from clean tan", mg, "truth px", int(tt.sum()), "TEE frac", None if f is None else round(f, 4),
          "map clean %.2f rp %.2f ratio %.3f" % (d0[tt].mean(), d1[tt].mean(), d1[tt].mean() / max(d0[tt].mean(), 1e-6)))
print("  levels clean", r0["masks"]["levels"], "rp", r1["masks"]["levels"])
print("  g_tee in truth: clean %.3f rp %.3f" % (r0["dd"]["g_tee"][t_tee].mean(), r1["dd"]["g_tee"][t_tee].mean()))
