import sys, pickle, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, ".")
import freckles14 as F
from tune import load
v, tag = sys.argv[1:3]
view, cc, cb, masks = load(v)
R = pickle.load(open(f"run_{v}_{tag}.pkl", "rb"))
occ = masks["occ_clothed"]; docc = F.edt(occ)
vc = masks["vis_clothed"]; vb = masks["vis_bare"]
for name in R["dots"]:
    D = R["dots"][name]; dens = R["dens"][name]
    sup = F.area_masks(view["areas"][name], cb.shape[:2])[0]
    kc = F._drawn_mask_idx(D, F.keepout_mask(vc))
    for t, k in (("clothed", kc), ("all", np.arange(len(D)))):
        xy = D[k, :2]; dd = docc[xy[:, 1].astype(int), xy[:, 0].astype(int)]
        out = []
        for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 10), (10, 20), (20, 40)):
            sel = sup & vc & (docc >= lo) & (docc < hi)
            a = sel.sum(); n = ((dd >= lo) & (dd < hi)).sum()
            if a < 50: continue
            out.append(f"{lo}-{hi}: {n/a*2500:5.1f} (map {dens[sel].mean():4.1f})")
        print(name, t, " | ".join(out))
