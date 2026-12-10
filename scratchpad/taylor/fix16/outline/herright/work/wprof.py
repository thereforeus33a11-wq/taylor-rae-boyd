"""wprof.py IMG x y [r] : per-sample profile (x, y, w, b, pos_res, curv_res, junc) of the edge chain(s) passing near (x, y)"""
import sys, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb, background_model
from silhouette import edge_chains
from metrics import chain_metrics
img = load_rgb(sys.argv[1]); x, y = float(sys.argv[2]), float(sys.argv[3]); r = int(sys.argv[4]) if len(sys.argv) > 4 else 40
bgm, _, _ = background_model(img)
box = (int(x - r - 30), int(y - r - 30), int(x + r + 30), int(y + r + 30))
for c in edge_chains(img, {"bg_model": bgm}, roi=box):
    m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"])
    if m is None: continue
    P = m["P"]; d = np.hypot(P[:, 0] - x, P[:, 1] - y)
    if d.min() > 6: continue
    sel = np.nonzero(d < r)[0]
    print("chain n=%d" % len(P))
    for i in sel[::2]:
        print("%4d %7.1f %7.1f w=%5.2f b=%5.2f pos=%6.3f curv=%7.4f j=%d" % (i, P[i, 0], P[i, 1], m["w"][i], m["b"][i], m["pos_res"][i], m["curv_res"][i], m["junc"][i]))
