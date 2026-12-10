import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
CT = FR + "/check_tool"
for v in ["back", "herleft", "herright"]:
    z = np.load(f"{CT}/dump_{v}.npz"); view = F.load_view(v)
    H, W = z["vis_c"].shape
    D = z["D"]; kc = np.array(sorted(set(z["kc"].tolist()))); kb = np.array(sorted(set(z["kb"].tolist())))
    # clothing in the clothed image = skin in bare but not skin in clothed (shorts)
    skc = F.skin_mask(z["cc"]); skb = F.skin_mask(z["cb"])
    cloth = skb & ~F.fill_small_holes(skc, 60, z["cc"])
    cloth = cv2.morphologyEx(cloth.astype(np.uint8), cv2.MORPH_OPEN, F.disk(2)).astype(bool)
    dcl = F.edt(cloth)
    for nm, (a, b) in zip(z["names"], z["offs"]):
        if not nm.startswith("butt"): continue
        sup = F.area_masks(view["areas"][nm], (H, W))[0]
        region = sup & ~cloth & z["vis_b"]           # skin visible in clothed image (approx)
        def prof(idx):
            idx = idx[(idx >= a) & (idx < b)]
            xy = D[idx, :2]; xi = np.clip(xy[:,0].astype(int),0,W-1); yi = np.clip(xy[:,1].astype(int),0,H-1)
            inr = region[yi, xi]; dd = dcl[yi, xi][inr]
            out = []
            for lo, hi in [(0,3),(3,6),(6,10),(10,16),(16,24),(24,40)]:
                area = (region & (dcl >= lo) & (dcl < hi)).sum()
                n = ((dd >= lo) & (dd < hi)).sum()
                out.append((lo, hi, n, round(n / max(area,1) * 2500, 1)))
            return out
        pc, pb = prof(kc), prof(kb)
        print(v, nm)
        for (lo,hi,nc,dc),(_,_,nb,db) in zip(pc,pb):
            print(f"   dist to shorts {lo:2d}-{hi:2d}px: clothed drawn {nc:4d} ({dc:5.1f}/50^2)   bare drawn {nb:4d} ({db:5.1f}/50^2)")
