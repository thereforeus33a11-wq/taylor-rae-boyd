import sys, numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import load_rgb, save_rgb, poly_mask, parse_points
import vecline
img = load_rgb("state/back_bare.png")
reg = poly_mask(img.shape, parse_points("836,1215;880,1205;935,1200;958,1225;960,1268;930,1300;880,1305;850,1265;836,1240"))
dbg = {}
out, ch = vecline.revector(img, reg, target_w=2.9, smooth=2.0, debug=dbg)
print(dbg.get("Wd")); print(len(dbg["paths"]), [len(p) for p in dbg["paths"]][:30], dbg["A"].max(), dbg["alpha"].max())
