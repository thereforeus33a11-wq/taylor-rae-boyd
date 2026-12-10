"""winstat.py IMG cx cy: all 40-px windows (step 20 and step 5) of the silhouette chain through (cx,cy) near it"""
import sys, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb, background_model
from metrics import chain_metrics, window_stats
from silhouette import edge_chains
img = load_rgb(sys.argv[1]); cx, cy = float(sys.argv[2]), float(sys.argv[3])
bgm, _, _ = background_model(img)
chains = edge_chains(img, {"bg_model": bgm}, roi=(int(cx - 60), int(cy - 60), int(cx + 60), int(cy + 60)))
c = min(chains, key=lambda c: np.hypot(*(c["pts"] - [cx, cy]).T).min())
m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"])
for w in window_stats(m, step=5):
    if np.hypot(w["cx"] - cx, w["cy"] - cy) < 30:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in w.items() if k in ("cx", "cy", "pos", "curv", "wj", "wjump", "bj", "fringe", "halo")})
