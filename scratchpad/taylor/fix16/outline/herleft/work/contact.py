"""contact.py KIND out_prefix: v14 | result crops (2x) of every changed region, tiled into sheets."""
import sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "../../tools")
from common import boxes_from_mask
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k = sys.argv[1]; out = sys.argv[2]
a = Image.open(f"{SCR}/fix14/herleft/{k}_v14.png").convert("RGB")
b = Image.open(f"state/clean_{k}.png").convert("RGB")
A, Bn = np.asarray(a).astype(int), np.asarray(b).astype(int)
chg = np.abs(A - Bn).max(-1) > 3
boxes = boxes_from_mask(chg, grow=10, merge=10)
tiles = []
for (x0, y0, x1, y1) in boxes:
    # split tall boxes into 110 px tall pieces
    for yy in range(y0, y1, 110):
        y2 = min(y1, yy + 110)
        if chg[yy:y2, x0:x1].sum() < 15:
            continue
        w, h = x1 - x0, y2 - yy
        s = 2
        t = Image.new("RGB", (w * s * 2 + 6, h * s + 14), (255, 255, 255))
        t.paste(a.crop((x0, yy, x1, y2)).resize((w * s, h * s), Image.NEAREST), (0, 14))
        t.paste(b.crop((x0, yy, x1, y2)).resize((w * s, h * s), Image.NEAREST), (w * s + 6, 14))
        ImageDraw.Draw(t).text((2, 1), f"{k} {x0},{yy}-{x1},{y2}", fill=(255, 0, 0))
        tiles.append(t)
# pack into sheets of max width 1500
sheets, row, rows, W = [], [], [], 1500
x = 0
for t in tiles:
    if x + t.width > W and row:
        rows.append(row); row = []; x = 0
    row.append(t); x += t.width + 8
if row: rows.append(row)
cur, hsum, n = [], 0, 0
def flush(cur, n):
    H = sum(max(t.height for t in r) + 8 for r in cur)
    S = Image.new("RGB", (W, H), (240, 240, 240))
    y = 0
    for r in cur:
        x = 0
        for t in r:
            S.paste(t, (x, y)); x += t.width + 8
        y += max(t.height for t in r) + 8
    S.save(f"{out}_{n}.png"); print(f"{out}_{n}.png", S.size)
for r in rows:
    h = max(t.height for t in r) + 8
    if hsum + h > 1400 and cur:
        flush(cur, n); n += 1; cur, hsum = [], 0
    cur.append(r); hsum += h
if cur: flush(cur, n)
print(len(boxes), "boxes", len(tiles), "tiles")
