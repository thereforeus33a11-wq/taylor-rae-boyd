import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
from PIL import Image
tiles = []
for v in ["back", "herleft", "front"]:
    z = np.load(f"{FR}/check_tool/dump_{v}.npz"); view = F.load_view(v)
    b0 = F.load_rgb(f"{FR}/check_tool/in/{v}/bare_v13.png"); c0 = F.load_rgb(f"{FR}/check_tool/in/{v}/clothed_v13.png")
    for nm, orig, clean, rem in (("bare", b0, z["cb"], z["rem_b"]), ("clothed", c0, z["cc"], z["rem_c"])):
        dif = np.abs(orig.astype(int) - clean.astype(int)).max(-1)
        n, lab, st, cen = cv2.connectedComponentsWithStats((dif > 0).astype(np.uint8), 8)
        L0, L1 = F.lum(orig), F.lum(clean)
        # texture: high-pass std inside each changed blob vs a ring around it
        hp1 = L1 - cv2.GaussianBlur(L1, (0, 0), 1.5); hp0 = L0 - cv2.GaussianBlur(L0, (0, 0), 1.5)
        ratios = []; bright = []; resid = []
        for i in range(1, n):
            x, y, w, h, ar = st[i]
            if ar < 4: continue
            m = lab == i
            ring = cv2.dilate(m.astype(np.uint8), F.disk(5)).astype(bool) & ~cv2.dilate(m.astype(np.uint8), F.disk(1)).astype(bool) & (dif == 0)
            if ring.sum() < 10: continue
            ratios.append(hp1[m].std() / max(hp0[ring].std(), 1e-3))
            bright.append(L1[m].mean() - np.median(L0[ring]))
        ratios = np.array(ratios); bright = np.array(bright)
        print(f"{v:8s} {nm:7s} changed blobs {n-1}, px {int((dif>0).sum())}, max size {st[1:,4].max() if n>1 else 0}; grain ratio fill/ring median {np.median(ratios):.2f} p10 {np.percentile(ratios,10):.2f}; fill-ring brightness median {np.median(bright):+.1f} p10 {np.percentile(bright,10):+.1f} p90 {np.percentile(bright,90):+.1f}")
        # residual old freckles: detector on clean image inside erase polygons, matched to dots in orig
        er = np.zeros(dif.shape, bool)
        for p in view["erase"]: er |= F.poly_mask(dif.shape, p)
        sk = F.skin_mask(clean) & ~F.hair_mask(clean)
        d0 = F.detect_dots(orig, er & sk, min_contrast=10, max_d=6); d1 = F.detect_dots(clean, er & sk, min_contrast=10, max_d=6)
        print(f"           detections (mc10) in erase polygons: before {len(d0)}, after {len(d1)}")
        if v == "back" and nm == "bare":
            json_out = [(round(d["x"]), round(d["y"]), round(d["contrast"])) for d in d1]
            print("           residual examples:", json_out[:40])
