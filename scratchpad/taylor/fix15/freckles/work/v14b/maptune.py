"""Map-only tuning: region means of the density map and line metrics, plus an overlay."""
import sys, importlib, json, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, FR + "/work/v14b")
import freckles14 as F
from tune import load
from viewcrops import dens_ov
RATIO = dict(crescent=0.40, mid=0.55, upper=0.6, tan_near=0.62, tan_far=0.65, arm=0.65, support=0.55)
v = sys.argv[1]
areas = sys.argv[2].split(",") if len(sys.argv) > 2 else None
view, cc, cb, masks = load(v)
regs = F.view_regions(view, cb.shape[:2], masks)
tot = np.zeros(cb.shape[:2], np.float32)
for name, a in view["areas"].items():
    d = F.area_density(a, cb.shape[:2])
    tot += d
    if areas and name not in areas: continue
    sup = F.area_masks(a, cb.shape[:2])[0]
    out = [name]
    for k, m in regs.items():
        if k.split(":")[0] != name: continue
        rn = k.split(":")[1] if ":" in k else "support"
        vis = masks["vis_clothed"] if rn == "crescent" else masks["vis_bare"]
        mm = m & vis
        if mm.sum() < 50: continue
        out.append(f"{rn} {d[mm].mean():.1f}(~{d[mm].mean()*RATIO.get(rn,.55):.0f})")
    reg_b = sup & masks["vis_bare"]
    sh = F.step_ratio(d, masks["hem"] & sup, masks["vis_clothed"], reg_b)
    stn = F.step_ratio(d, masks["tan_step"] & sup, masks["tan"] < 0.5, reg_b)
    cv = F.along_line_cv(d, masks["tan_step"] & sup, masks["tan"] < 0.5, reg_b)
    s1 = F.stencil_field(d, masks["hem"] & cv2.dilate(sup.astype(np.uint8), F.disk(30)).astype(bool), sup)
    s2 = F.stencil_field(d, masks["tan_step"] & cv2.dilate(sup.astype(np.uint8), F.disk(30)).astype(bool), sup)
    f = lambda x: "-" if x is None else "%.2f" % x
    out.append(f"step_hem {f(sh)} step_tan {f(stn)} cv {f(cv)} stn_hem {s1:.2f} stn_tan {s2:.2f} expected {d.sum()/2500:.0f}")
    print(" | ".join(out))
if len(sys.argv) > 3:
    x0, y0, x1, y1 = [int(t) for t in sys.argv[3].split(",")]
    k = float(sys.argv[4]) if len(sys.argv) > 4 else 1
    o = dens_ov(cb[y0:y1, x0:x1].astype(np.float32), tot[y0:y1, x0:x1], 90 if tot.max() > 20 else 15)
    o[masks["hem"][y0:y1, x0:x1]] = (0, 255, 255); o[masks["tan_step"][y0:y1, x0:x1]] = (255, 255, 0)
    F.save_rgb(cv2.resize(o, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST), f"{FR}/work/v14b/map_{v}.png")
