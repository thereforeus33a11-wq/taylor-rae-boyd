import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ["back", "front", "herleft", "herright"]:
    z = np.load(f"{FR}/check_tool/dump_{v}.npz"); view = F.load_view(v); H, W = z["vis_c"].shape
    cb = z["cb"].astype(np.float32)
    # tan step from the raw hue ratio (not smoothstep-thresholded): gradient of a lightly blurred G/R
    gr = cv2.GaussianBlur(cb[...,1] / np.maximum(cb[...,0], 1), (0,0), 1.0)
    gx, gy = cv2.Sobel(gr, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gr, cv2.CV_32F, 0, 1, ksize=3)
    skb = F.skin_mask(z["cb"]); inner = cv2.erode(skb.astype(np.uint8), F.disk(4)).astype(bool)
    step = (np.hypot(gx, gy) > 0.06) & inner
    step = cv2.morphologyEx(step.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2,2),np.uint8)).astype(bool)
    n, lab, st, _ = cv2.connectedComponentsWithStats(step.astype(np.uint8), 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 60; step = keep[lab]
    # thin to a centre line
    dstep = F.edt(step)
    D = z["D"]; kb = np.array(sorted(set(z["kb"].tolist()))); kc = np.array(sorted(set(z["kc"].tolist())))
    for nm, (a, b) in zip(z["names"], z["offs"]):
        sup = F.area_masks(view["areas"][nm], (H, W))[0]
        dens = np.load(f"{FR}/maps/{v}_{nm}.npy")
        for lab_, K in (("bare", kb),):
            idx = K[(K >= a) & (K < b)]
            xy = D[idx, :2]; xi, yi = xy[:,0].astype(int), xy[:,1].astype(int)
            dd = dstep[yi, xi]
            reg = sup & z["vis_b"]
            a_near = (reg & (dstep < 4)).sum(); a_mid = (reg & (dstep >= 6) & (dstep < 24)).sum()
            n_near = (dd < 4).sum(); n_mid = ((dd >= 6) & (dd < 24)).sum()
            hug = (n_near / max(a_near,1)) / (n_mid / max(a_mid,1)) if n_mid else float('nan')
            sf = F.stencil_field(dens, step, reg)
            print(f"{v:8s} {nm:17s} real tan steps: dots within 4px {n_near:3d} (area {a_near:5d}) hugging(0-4 vs 6-24) {hug:4.2f}  stencil vs real steps {sf:4.2f}")
