import sys, numpy as np, cv2, json
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
v, cp, bp = sys.argv[1:4]
view = F.load_view(v)
c = F.load_rgb(cp)[..., :3]; b = F.load_rgb(bp)[..., :3]
res = F.apply_view15(view, c, b)
m = res["masks"]; dd = res["dd"]; dens = res["dens"]
print("tidy", res["tidy"])
D = F.as_dots(res["dots"])
H, W = dens.shape
kb = res["kept_bare"]
fb = D[kb]; fb = fb[fb[:, 9] == F.KIND_FRECKLE]
lines = m["hem"] | m["tan_step"]
ldist = F.edt(lines | m["ink"])
xy = fb[:, :2].astype(np.float64)
da = dens[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)]
cl = F.find_line_clusters(xy, ldist, da)
print("acceptance clumps", [(xy[g].round(1).tolist(), da[g].round(1).tolist(), ldist[xy[g][:,1].astype(int), xy[g][:,0].astype(int)].round(1).tolist()) for g in cl])
# what tidy sees
vis_f = F.freckle_visible(m)
ko_b = F.keepout_mask(vis_f)
kt = F._drawn_idx(D, ko_b)
print("drawn by tidy idx", len(kt), "kept_bare", len(kb), "freckles in kept", len(fb))
lines_t = m["hem"] | m["tan_step"] | m["ink"]
ldist_t = F.edt(lines_t)
xy2 = D[kt, :2].astype(np.float64)
da2 = dens[np.clip(xy2[:, 1].astype(int), 0, H - 1), np.clip(xy2[:, 0].astype(int), 0, W - 1)]
print("tidy-view clumps", len(F.find_line_clusters(xy2, ldist_t, da2)))
s = set(map(tuple, D[kt][:, :2].round(2).tolist())); s2 = set(map(tuple, fb[:, :2].round(2).tolist()))
print("in acceptance not in tidy", len(s2 - s), "in tidy not acceptance", len(s - s2))
for g in cl:
    x, y = xy[g].mean(0).astype(int)
    crop = res["bare"][y-30:y+30, x-30:x+30]
    cv2.imwrite(FR + "/work15/r1/dbg_clump_%s_%d_%d.png" % (v, x, y), cv2.resize(crop[..., ::-1], None, fx=6, fy=6, interpolation=cv2.INTER_NEAREST))
