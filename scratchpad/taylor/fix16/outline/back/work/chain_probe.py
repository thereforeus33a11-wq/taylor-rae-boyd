import sys, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
import gate as G
from metrics import chain_metrics
from silhouette import edge_chains
res = G.load_rgb(sys.argv[1])
cx, cy = float(sys.argv[2]), float(sys.argv[3])
bgm, bgmask, _ = G.background_model(res)
box = (int(cx - 60), int(cy - 60), int(cx + 60), int(cy + 60))
for c in edge_chains(res, {"bg_model": bgm}, roi=box):
    m = chain_metrics(res, bgm, c["pts"], c["out"], c["closed"])
    if m is None: continue
    P = m["P"]; d = np.hypot(P[:, 0] - cx, P[:, 1] - cy); i = int(np.argmin(d))
    if d[i] > 6: continue
    sl = slice(max(0, i - 6), i + 7)
    print("chain len", len(P), "closest", P[i].round(1), "nin", m["nin"][i].round(2))
    print(" halo", m["halo"][sl].round(1)); print(" b", m["b"][sl].round(1)); print(" w", np.round(m["w"][sl], 2)); print(" fringe", np.round(m["fringe"][sl], 1))
