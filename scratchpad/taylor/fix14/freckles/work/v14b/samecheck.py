import sys, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
v = sys.argv[1]
view = F.load_view(v)
FIX13 = FR + "/../../fix13"
cin = F.load_rgb(f"{FIX13}/{v}/clothed_v13.png"); bin_ = F.load_rgb(f"{FIX13}/{v}/bare_v13.png")
res = F.apply_view(view, cin, bin_, erase=True, maps_dir=FR + "/maps")
same0 = np.abs(cin[..., :3].astype(int) - bin_[..., :3].astype(int)).max(-1) == 0
d_clean = np.abs(res["clean_clothed"].astype(int) - res["clean_bare"].astype(int)).max(-1) > 0
d_out = np.abs(res["clothed"].astype(int) - res["bare"].astype(int)).max(-1) > 0
m = res["masks"]
print("same&diff clean", (same0 & d_clean).sum(), "same&diff out", (same0 & d_out).sum())
bad = same0 & d_out & ~d_clean
print("from layer:", bad.sum(), "visb!=visc there:", (bad & (m["vis_bare"] != m["vis_clothed"])).sum())
ys, xs = np.nonzero(same0 & d_out)
if len(ys): print("bbox", xs.min(), ys.min(), xs.max(), ys.max())
