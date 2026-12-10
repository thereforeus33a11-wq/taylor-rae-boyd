import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
def resample(pts, step=2.0):
    out = []
    for p, q in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.hypot(q[0]-p[0], q[1]-p[1]) / step))
        for t in np.linspace(0, 1, n, endpoint=False): out.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
    out.append(tuple(pts[-1][:2])); return np.array(out)
for v in ["back", "front", "herleft", "herright"]:
    z = np.load(f"{FR}/check_tool/dump_{v}.npz"); view = F.load_view(v); H, W = z["vis_c"].shape
    skb = F.skin_mask(z["cb"]); skb = cv2.morphologyEx(skb.astype(np.uint8), cv2.MORPH_CLOSE, F.disk(2)).astype(bool)
    tanb = (z["tan"] > 0.5)
    tan_edge = tanb & ~cv2.erode(tanb.astype(np.uint8), F.disk(1)).astype(bool) & cv2.erode(skb.astype(np.uint8), F.disk(3)).astype(bool)
    # pale skin edge next to tan only
    pale = skb & ~tanb
    tan_edge &= cv2.dilate(pale.astype(np.uint8), F.disk(2)).astype(bool)
    skc = F.fill_small_holes(F.skin_mask(z["cc"]), 60, z["cc"])
    cloth = skb & ~skc; cloth = cv2.morphologyEx(cloth.astype(np.uint8), cv2.MORPH_OPEN, F.disk(2)).astype(bool)
    hem_edge = skc & cv2.dilate(cloth.astype(np.uint8), F.disk(1)).astype(bool) & skb
    sil = cv2.erode(skb.astype(np.uint8), F.disk(1)).astype(bool); out_edge = skb & ~sil
    dt, dh, do = F.edt(tan_edge), F.edt(hem_edge), F.edt(F.line_mask(z["cb"]))
    for nm, a in view["areas"].items():
        for key, dmap in (("tan_line", dt), ("sleeve_line", dt), ("hem", dh), ("outline", do)):
            if not a.get(key): continue
            P = resample(a[key]); xi = np.clip(P[:,0].astype(int),0,W-1); yi = np.clip(P[:,1].astype(int),0,H-1)
            d = dmap[yi, xi]
            print(f"{v:8s} {nm:17s} {key:11s}: distance from polyline to the actual line in the image: median {np.median(d):5.1f}px  p90 {np.percentile(d,90):5.1f}  max {d.max():5.1f}")
