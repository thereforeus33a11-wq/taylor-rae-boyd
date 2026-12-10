import sys, numpy as np, cv2, json, math
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
CT = FR + "/check_tool"
z = np.load(f"{CT}/dump_back.npz"); view = F.load_view("back")
H, W = z["vis_c"].shape
a = view["areas"]["butt_herleft"]
# --- 1) visible_crescent_clothed_mean_per50, recomputed with my own region + counting
sup = np.zeros((H, W), np.uint8); cv2.fillPoly(sup, [np.array(a["support"], np.int32)], 1)
cre = np.zeros((H, W), np.uint8); cv2.fillPoly(cre, [np.array(a["crescent"], np.int32)], 1)
mm = sup.astype(bool) & cre.astype(bool) & z["vis_c"]
after = F.detect_dots(z["oc"], mm, min_contrast=8, max_d=6)
before = F.detect_dots(z["cc"], mm, min_contrast=8, max_d=6)
p0 = np.array([[d["x"], d["y"]] for d in before])
new = [d for d in after if np.hypot(p0[:,0]-d["x"], p0[:,1]-d["y"]).min() > 2.0]
print("my mask area", mm.sum(), "detected", len(after), "pre-existing", len(before), "new", len(new),
      "mean/50^2 = %.2f" % (len(new) / mm.sum() * 2500))
# mask difference subpixel fillPoly vs integer
mm2 = F.poly_mask((H, W), a["support"]) & F.poly_mask((H, W), a["crescent"]) & z["vis_c"]
print("tool mask area", mm2.sum())
# --- 2) Clark-Evans of support (all dots of the area), my own brute force
names = list(z["names"]); i0, i1 = z["offs"][names.index("butt_herleft")]
D = z["D"][i0:i1]
S = F.area_masks(a, (H, W))[0]
inside = S[D[:,1].astype(int), D[:,0].astype(int)]
xy = D[inside, :2].astype(float)
n = len(xy); A = S.sum()
cnts, _ = cv2.findContours(S.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
P = sum(cv2.arcLength(c, True) for c in cnts)
d = np.sqrt(((xy[:,None]-xy[None])**2).sum(-1)); np.fill_diagonal(d, 1e9); nn = d.min(1)
R0 = nn.mean() / (0.5*math.sqrt(A/n)); R = nn.mean() / (0.5*math.sqrt(A/n) + (0.0514+0.041/math.sqrt(n))*P/n)
print(f"CE support: n={n} A={A} P={P:.0f} R_raw={R0:.3f} R_donnelly={R:.3f}")
s = json.load(open(f"{CT}/run1/back_stats.json"))
print("tool:", s["butt_herleft"]["regions"]["support"]["clark_evans"], s["butt_herleft"]["visible_1x"]["clothed"]["crescent"]["mean_per50"])
# --- 3) the best window of the clothed crescent: list the detections there for a manual count
wx, wy = s["butt_herleft"]["visible_1x"]["clothed"]["crescent"]["win_at"]
inw = [d for d in new if wx <= d["x"] < wx+50 and wy <= d["y"] < wy+50]
cov = mm[wy:wy+50, wx:wx+50].mean()
print("window", wx, wy, "dets", len(inw), "coverage", round(cov,3), "-> per50", round(len(inw)/cov,1))
json.dump(dict(win=[wx,wy], dets=[[round(d["x"],1), round(d["y"],1), round(d["contrast"],1)] for d in inw]), open(f"{CT}/win_dets.json","w"))
