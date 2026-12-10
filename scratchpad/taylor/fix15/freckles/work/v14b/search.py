import sys, json, itertools, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, ".")
import freckles14 as F
from tune import load
import os
view, cc, cb, masks = load(os.environ.get("VIEW", "back"))
shape = cb.shape[:2]
regs = F.view_regions(view, shape, masks)
def metrics(name, a):
    d = F.area_density(a, shape)
    sup = F.area_masks(a, shape)[0]
    r = {}
    for rn in ("crescent", "mid", "upper", "tan_near", "tan_far"):
        m = regs.get(name + ":" + rn, np.zeros(shape, bool)) & (masks["vis_clothed"] if rn == "crescent" else masks["vis_bare"])
        r[rn] = float(d[m].mean())
    reg_b = sup & masks["vis_bare"]
    r["sh"] = F.step_ratio(d, masks["hem"] & sup, masks["vis_clothed"], reg_b)
    r["st"] = F.step_ratio(d, masks["tan_step"] & sup, masks["tan"] < 0.5, reg_b)
    r["cv"] = F.along_line_cv(d, masks["tan_step"] & sup, masks["tan"] < 0.5, reg_b)
    r["stn"] = F.stencil_field(d, masks["tan_step"] & sup, reg_b)
    r["snh"] = F.stencil_field(d, masks["hem"] & sup, reg_b)
    return r
def score(r):
    s = ((r["crescent"] - 78) / 8) ** 2 + max(0, (r["upper"] - 13) / 3) ** 2 + max(0, (r["mid"] - 40) / 6) ** 2 \
        + max(0, (25 - r["mid"]) / 6) ** 2 + ((r["tan_near"] - 38) / 6) ** 2 + max(0, (r["tan_far"] - 14) / 3) ** 2 \
        + max(0, (r["sh"] - 1.2) / 0.05) ** 2 + max(0, (r["st"] - 1.2) / 0.05) ** 2 + max(0, (0.4 - (r["cv"] if r["cv"] is not None else 1)) / 0.05) ** 2 + max(0, (r["stn"] - 0.72) / 0.02) ** 2 + max(0, (r["snh"] - 0.72) / 0.02) ** 2
    return s
name = sys.argv[1]
base = json.loads(json.dumps(view["areas"][name]))
grid = json.loads(sys.argv[2])
keys = list(grid)
res = []
for vals in itertools.product(*[grid[k] for k in keys]):
    a = json.loads(json.dumps(base))
    P = dict(zip(keys, vals))
    for k, v in P.items():
        if k == "seed":
            a["seed"] = v
        elif k == "peak" or k.startswith("p."):
            a["params"][k[2:] if k.startswith("p.") else k] = v
        else:
            i, fld, j = k.split(".")       # e.g. "0.c.1" -> blobs[0]["c"][1] += v ; "2.w.-" -> blobs[2]["w"] = v
            i = int(i)
            if j == "-":
                a["blobs"][i][fld] = v
            else:
                a["blobs"][i][fld][int(j)] += v
    r = metrics(name, a)
    res.append((score(r), P, r))
res.sort(key=lambda t: t[0])
for s, P, r in res[:6]:
    print("%.2f" % s, P, {k: (round(v, 2) if v is not None else None) for k, v in r.items()})
