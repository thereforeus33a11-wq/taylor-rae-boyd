import sys, json, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
import gate as G
from scipy import ndimage as ndi
base = G.load_rgb(sys.argv[1]); res = G.load_rgb(sys.argv[2]); out = sys.argv[3]
th = dict(G.DEFAULT_THRESH)
S = G.load_json(G.os.path.join(G.TOOLS, "style.json"))
th.update({k: v for k, v in S.get("thresholds", {}).items() if isinstance(v, (int, float))})
diff = (np.rint(base) != np.rint(res)).any(-1)
region = ndi.binary_dilation(diff, iterations=4)
bgm_r, bgmask_r, _ = G.background_model(res); bgm_b, _, _ = G.background_model(base)
near = ndi.binary_dilation(diff, iterations=12)
gaps = G.gap_pixels(res, bgmask_r) & near
print("gaps at", np.argwhere(gaps)[:, ::-1].tolist())
wins = []
for box in G.boxes_from_mask(diff, grow=30, merge=8):
    wins += G.region_windows(base, bgm_b, box, region)
rows = []
for w in wins:
    bad = [k for k in ("pos", "curv", "wj") if np.isfinite(w[k]) and w[k] > th[k]]
    if w["wjump"] > th["wjump"]: bad.append("wjump")
    if np.isfinite(w.get("bj", np.nan)) and w["bj"] > th["bj"]: bad.append("bj")
    if np.isfinite(w.get("fringe", np.nan)) and w["fringe"] > th["fringe"]: bad.append("fringe")
    if np.isfinite(w.get("halo", np.nan)) and w["halo"] > 0.02: bad.append("halo")
    if bad:
        rows.append(dict(cx=round(float(w["cx"]), 1), cy=round(float(w["cy"]), 1), bad=bad,
                         **{k: (round(float(w[k]), 3) if np.isfinite(w[k]) else None) for k in ("pos", "curv", "wj", "wjump", "bj", "fringe", "halo")}))
print("thresholds", th)
print("windows", len(wins), "failing", len(rows))
from collections import Counter
print(Counter(b for r in rows for b in r["bad"]))
json.dump(rows, open(out, "w"), indent=0)
