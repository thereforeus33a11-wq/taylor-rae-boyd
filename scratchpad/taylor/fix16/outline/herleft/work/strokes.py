"""strokes.py IMG contours.json x0 y0 x1 y1 out.png -> draw internal strokes with ids"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
img = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
J = json.load(open(sys.argv[2]))
x0, y0, x1, y1 = map(int, sys.argv[3:7]); s = 4
tile = Image.fromarray(img[y0:y1, x0:x1]).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
d = ImageDraw.Draw(tile)
cols = [(255, 0, 0), (0, 220, 0), (0, 80, 255), (255, 0, 255), (0, 220, 220), (255, 160, 0), (160, 0, 255), (255, 255, 0)]
i = 0
for c in J["contours"]:
    P = np.asarray(c["pts"], float)
    bb = c["bbox"]
    if bb[2] < x0 or bb[0] > x1 or bb[3] < y0 or bb[1] > y1:
        continue
    col = cols[i % len(cols)]; i += 1
    d.line([((p[0] - x0 + .5) * s, (p[1] - y0 + .5) * s) for p in P], fill=col, width=2)
    m = P[len(P) // 2]
    d.text(((m[0] - x0) * s + 4, (m[1] - y0) * s), c["id"], fill=col)
    print(c["id"], c["type"], int(c["length"]), np.round(P[0]).astype(int).tolist(), np.round(P[-1]).astype(int).tolist())
tile.save(sys.argv[7])
