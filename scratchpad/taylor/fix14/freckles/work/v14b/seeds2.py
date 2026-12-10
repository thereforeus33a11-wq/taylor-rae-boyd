import sys, json, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
v, area = sys.argv[1], sys.argv[2]
seeds = [int(x) for x in sys.argv[3].split(",")]
view0 = F.load_view(v)
FIX13 = FR + "/../../fix13"
cin = F.load_rgb(f"{FIX13}/{v}/clothed_v13.png"); bin_ = F.load_rgb(f"{FIX13}/{v}/bare_v13.png")
cc, cb, rc, rb = F.erase_view(view0, cin, bin_)
masks = F.view_masks(cc, cb, view0, F.no_dot_polys(view0))
for sd in seeds:
    view = json.loads(json.dumps(view0)); view["areas"][area]["seed"] = sd
    res = F.apply_view(view, cc, cb, erase=False, masks=masks)
    acc = F.acceptance(view, res)
    fails = [(c["check"], c["value"]) for c in acc if not c["ok"] and c["area"] in (area, "view")]
    c = res["stats"][area]["visible_1x"]["clothed"]["crescent"]
    print(sd, "crescent %.1f (n %d)" % (c["mean_per50"], c["detected"]), "FAILS", fails, flush=True)
