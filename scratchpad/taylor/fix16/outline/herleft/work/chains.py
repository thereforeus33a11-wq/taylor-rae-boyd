"""chains.py IMG x0 y0 x1 y1 out.png [outdir]  -> list/draw edge chains in the roi"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
sys.path.insert(0, ".")
import reink_hl as rk
from common import load_rgb, background_model
from silhouette import edge_chains
img = load_rgb(sys.argv[1]); x0, y0, x1, y1 = map(int, sys.argv[2:6]); out = sys.argv[6]
bgm, _, _ = background_model(img)
if len(sys.argv) > 7:
    ch = rk.internal_edge_chains(img, (x0, y0, x1, y1), [float(v) for v in sys.argv[7].split(",")])
else:
    ch = edge_chains(img, {"bg_model": bgm}, roi=(x0, y0, x1, y1))
s = 3
tile = Image.fromarray(np.clip(img[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
d = ImageDraw.Draw(tile)
cols = [(255, 0, 0), (0, 200, 0), (0, 0, 255), (255, 0, 255), (0, 200, 200), (255, 140, 0), (120, 0, 200), (0, 0, 0)]
for i, c in enumerate(ch):
    P = np.asarray(c["pts"])
    if len(P) < 6:
        continue
    col = cols[i % len(cols)]
    d.line([((p[0] - x0 + .5) * s, (p[1] - y0 + .5) * s) for p in P], fill=col, width=1)
    d.text(((P[len(P)//2][0] - x0) * s + 3, (P[len(P)//2][1] - y0) * s), str(i), fill=col)
    print(i, len(P), "closed" if c["closed"] else "", np.round(P[0]).astype(int).tolist(), np.round(P[-1]).astype(int).tolist())
tile.save(out)
