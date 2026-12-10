"""windump.py BASE RES x y : per-sample w, wsm, residual, junc for the gate window centred nearest (x,y)"""
import sys, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb, background_model, boxes_from_mask, gsmooth1d
from silhouette import edge_chains
from metrics import chain_metrics, window_stats
from scipy import ndimage as ndi
base = load_rgb(sys.argv[1]); res = load_rgb(sys.argv[2]); x, y = float(sys.argv[3]), float(sys.argv[4])
diff = (np.rint(base) != np.rint(res)).any(-1)
bgm, _, _ = background_model(res)
best = None
for box in boxes_from_mask(diff, grow=30, merge=8):
    if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]): continue
    for c in edge_chains(res, {"bg_model": bgm}, roi=box):
        m = chain_metrics(res, bgm, c["pts"], c["out"], c["closed"])
        if m is None: continue
        for wd in window_stats(m):
            d = np.hypot(wd["cx"] - x, wd["cy"] - y)
            if best is None or d < best[0]: best = (d, m, wd)
d, m, wd = best
w = m["w"]; junc = m["junc"]; N = len(w)
wv = np.isfinite(w) & ~junc; idx = np.arange(N); wfill = np.interp(idx, idx[wv], w[wv]); wsm = gsmooth1d(wfill, 4.0)
print("window", wd["a"], wd["z"], "wj", round(wd["wj"], 3))
for i in range(wd["a"], wd["z"]):
    print("%4d %6.1f %6.1f w=%5.2f sm=%5.2f res=%+.2f j=%d b=%.2f pos=%+.3f curv=%+.4f" % (i, m["P"][i, 0], m["P"][i, 1], w[i], wsm[i], w[i] - wsm[i], junc[i], m["b"][i], m["pos_res"][i], m["curv_res"][i]))
