import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ["back", "herleft", "herright"]:
    z = np.load(f"{FR}/check_tool/dump_{v}.npz"); view = F.load_view(v); H, W = z["vis_c"].shape
    tan = z["tan"]; vis = z["vis_c"]
    pale = (tan < 0.5) & F.skin_mask(z["cb"])
    dpale = F.edt(pale)
    for nm, a in view["areas"].items():
        if not nm.startswith("butt"): continue
        sup = F.area_masks(a, (H, W))[0]
        for img_name, img, img0, vm in (("clothed", z["oc"], z["cc"], z["vis_c"]), ("bare", z["ob"], z["cb"], z["vis_b"])):
            for lo, hi in ((0, 17), (17, 34), (34, 60)):
                band = sup & vm & (tan > 0.5) & (dpale >= lo) & (dpale < hi)
                if band.sum() < 200: continue
                aft = F.detect_dots(img, band, min_contrast=8, max_d=6); bef = F.detect_dots(img0, band, min_contrast=8, max_d=6)
                p0 = np.array([[d["x"], d["y"]] for d in bef]).reshape(-1, 2)
                new = [d for d in aft if len(p0) == 0 or np.hypot(p0[:,0]-d["x"], p0[:,1]-d["y"]).min() > 2]
                xy = np.array([[d["x"], d["y"]] for d in new]).reshape(-1, 2)
                wd = F.window_density(xy, band)
                print(f"{v:8s} {nm:13s} {img_name:7s} tan {lo:2d}-{hi:2d}px below pale: area {band.sum():6d} visible {len(new):4d} mean {len(new)/band.sum()*2500:5.1f}/50^2  win p90 {wd['p90']:5.1f} max {wd['max']:5.1f}")
