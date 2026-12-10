import sys, numpy as np, cv2
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
v, cp, bp = sys.argv[1:4]
view = F.load_view(v)
c = F.load_rgb(cp)[..., :3]; b = F.load_rgb(bp)[..., :3]
res = F.apply_view15(view, c, b)
m = res["masks"]
lm = res["layer"] * m["vis_clothed"][..., None]
dr = 1.0 - np.exp(lm.mean(-1))
nb = cv2.dilate(dr, np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], np.uint8))
sp = np.argwhere((dr > 0.025) & (nb < 0.25 * dr))
print("specks", sp.tolist())
D = F.as_dots(res["dots"])
occ = m["occ_clothed"]; vc = m["vis_clothed"]; vb = m["vis_bare"]; same = m["same"]
for y, x in sp:
    d = np.hypot(D[:, 0] - x, D[:, 1] - y)
    j = np.argsort(d)[:3]
    print("near dots", D[j][:, [0, 1, 2, 9]].round(2).tolist(), "dist", d[j].round(2).tolist())
    print("vis_c window\n", vc[y-4:y+5, x-4:x+5].astype(int))
    print("occ window\n", occ[y-4:y+5, x-4:x+5].astype(int))
    print("vis_b window\n", vb[y-4:y+5, x-4:x+5].astype(int))
    print("same window\n", same[y-4:y+5, x-4:x+5].astype(int))
    print("skin_c window\n", m["skin_c"][y-4:y+5, x-4:x+5].astype(int))
    print("lines_c window\n", m["lines_clothed"][y-4:y+5, x-4:x+5].astype(int))
