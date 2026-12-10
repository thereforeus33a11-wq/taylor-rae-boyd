import sys, json
sys.argv = sys.argv
import tune, freckles14 as F
v, area = sys.argv[1], sys.argv[2]
seeds = [int(x) for x in sys.argv[3].split(",")]
view0, cc, cb, masks = tune.load(v)
for sd in seeds:
    view = json.loads(json.dumps(view0))
    view["areas"][area]["seed"] = sd
    res = F.apply_view(view, cc, cb, erase=False, masks=masks)
    acc = F.acceptance(view, res)
    fails = [(c["check"], c["value"]) for c in acc if not c["ok"] and c["area"] in (area, "view")]
    s = res["stats"][area]
    print(sd, "hem_band", s.get("clothed_hem_band_ratio"), s.get("clothed_hem_band_expected"), "FAILS", fails, flush=True)
