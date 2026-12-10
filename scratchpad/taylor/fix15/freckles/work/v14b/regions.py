import sys, pickle, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, FR + "/work/v14b")
import freckles14 as F
from tune import load
v, tag = sys.argv[1:3]
view, cc, cb, masks = load(v)
R = pickle.load(open(f"{FR}/work/v14b/run_{v}_{tag}.pkl", "rb"))
regs = F.view_regions(view, cb.shape[:2], masks)
for k, m in regs.items():
    name = k.split(":")[0]
    if name not in R["dens"]: continue
    d = R["dens"][name]
    D = R["dots"][name]
    xi = np.clip(D[:, 0].astype(int), 0, m.shape[1]-1); yi = np.clip(D[:, 1].astype(int), 0, m.shape[0]-1)
    vis = masks["vis_clothed"] if k.endswith("crescent") else masks["vis_bare"]
    mm = m & vis
    if mm.sum() < 100: continue
    n = (mm[yi, xi]).sum()
    img = R["clothed"] if k.endswith("crescent") else R["bare"]
    clean = cc if k.endswith("crescent") else cb
    det = F.detect_dots(img, mm, 8, 6); det0 = F.detect_dots(clean, mm, 8, 6)
    print(f"{k:28s} area {mm.sum():6d} map {d[mm].mean():5.1f}  dots {n/mm.sum()*2500:5.1f}  visible {(len(det)-len(det0))/mm.sum()*2500:5.1f}")
