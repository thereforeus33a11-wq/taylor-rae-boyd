import sys, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
import paint_hr as pb
from common import background_model
from silhouette import edge_chains
from metrics import chain_metrics, window_stats
from scipy import ndimage as ndi
import fix2_hr as F
for slope in [0.05, 0.1, 0.15, 0.2, 0.3]:
  for soft in [0.0, 0.6]:
    img = np.zeros((200, 120, 3), np.float32); img[:] = 200
    img[:, :40] = (180, 112, 88)
    pts = [(60 + slope * (y - 100), float(y)) for y in range(10, 191, 10)]
    out, _, _ = F.sstroke(img, pts, 3.3, (20, 11, 14), soft=soft)
    bgm, _, _ = background_model(out)
    for c in edge_chains(out, {"bg_model": bgm}, roi=(30, 30, 110, 170)):
        m = chain_metrics(out, bgm, c["pts"], c["out"], c["closed"])
        if m is None: continue
        ws = window_stats(m)
        print(slope, soft, len(m["P"]), "curv max %.4f pos max %.3f" % (max(w["curv"] for w in ws), max(w["pos"] for w in ws)))
