"""prof.py IMG cx cy [r]: per-sample metrics (x, y, w, b, halo, fringe, pos_res, curv_res) along the silhouette chain
through (cx, cy) -- the same chains/metrics the gate uses."""
import sys
import numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb, background_model
from metrics import chain_metrics
from silhouette import edge_chains

img = load_rgb(sys.argv[1])
cx, cy = float(sys.argv[2]), float(sys.argv[3])
r = int(sys.argv[4]) if len(sys.argv) > 4 else 30
bgm, bgmask, _ = background_model(img)
box = (int(cx - 60), int(cy - 60), int(cx + 60), int(cy + 60))
chains = edge_chains(img, {"bg_model": bgm}, roi=box)
best = None
for c in chains:
    d = np.hypot(*(c["pts"] - [cx, cy]).T).min()
    if best is None or d < best[0]:
        best = (d, c)
c = best[1]
m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"])
P = m["P"]
k0 = int(np.argmin(np.hypot(*(P - [cx, cy]).T)))
print("chain dist", round(best[0], 2), "n", len(P), "k0", k0)
for k in range(max(0, k0 - r), min(len(P), k0 + r + 1)):
    print(f"{k:4d} {P[k,0]:7.1f} {P[k,1]:7.1f}  w {m['w'][k]:5.2f}  b {m['b'][k]:5.2f}  halo {m['halo'][k]:4.1f}  fr {m['fringe'][k]:6.1f}"
          f"  pos {m['pos_res'][k]:+.2f}  curv {m['curv_res'][k]:+.3f} {'J' if m['junc'][k] else ''}")
