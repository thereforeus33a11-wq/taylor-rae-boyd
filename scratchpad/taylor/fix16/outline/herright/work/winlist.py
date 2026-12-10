"""winlist.py BASE RES x y r : all gate windows (inside >= 0.5) whose centre is within r of (x,y), with inside fraction"""
import sys, json, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import gate
from common import load_rgb, background_model, boxes_from_mask
from silhouette import edge_chains
from metrics import chain_metrics, window_stats
from scipy import ndimage as ndi
base = load_rgb(sys.argv[1]); res = load_rgb(sys.argv[2]); x, y, r = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
diff = (np.rint(base) != np.rint(res)).any(-1)
region = ndi.binary_dilation(diff, iterations=4)
bgm, _, _ = background_model(res)
for box in boxes_from_mask(diff, grow=30, merge=8):
    if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]): continue
    for c in edge_chains(res, {"bg_model": bgm}, roi=box):
        m = chain_metrics(res, bgm, c["pts"], c["out"], c["closed"])
        if m is None: continue
        P = m["P"]
        xi = np.clip(np.rint(P[:, 0]).astype(int), 0, res.shape[1] - 1); yi = np.clip(np.rint(P[:, 1]).astype(int), 0, res.shape[0] - 1)
        ins = region[yi, xi]
        for w in window_stats(m):
            if np.hypot(w["cx"] - x, w["cy"] - y) > r: continue
            f = ins[w["a"]:w["z"]].mean()
            print("box", box, "a=%d z=%d c=(%.0f,%.0f) in=%.2f wj=%.3f curv=%.3f pos=%.3f wjump=%.2f" % (w["a"], w["z"], w["cx"], w["cy"], f, w["wj"], w["curv"], w["pos"], w["wjump"]))
