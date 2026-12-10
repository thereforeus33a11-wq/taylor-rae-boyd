"""crops.py OUT SCALE "img1|img2|..." "x0,y0,x1,y1;x0,y0,x1,y1;..."  -> one sheet, each box a row of side-by-side crops"""
import sys
from PIL import Image, ImageDraw
out, s, imgs, boxes = sys.argv[1], float(sys.argv[2]), sys.argv[3].split("|"), sys.argv[4].split(";")
ims = [Image.open(p).convert("RGB") for p in imgs]
rows = []
for b in boxes:
    x0, y0, x1, y1 = map(int, b.split(","))
    tiles = [im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.NEAREST) for im in ims]
    W = sum(t.width for t in tiles) + 4 * (len(tiles) - 1)
    H = max(t.height for t in tiles) + 12
    r = Image.new("RGB", (W, H), (255, 255, 255))
    x = 0
    for t in tiles:
        r.paste(t, (x, 12)); x += t.width + 4
    ImageDraw.Draw(r).text((2, 0), b, fill=(255, 0, 0))
    rows.append(r)
W = max(r.width for r in rows); H = sum(r.height + 4 for r in rows)
S = Image.new("RGB", (W, H), (230, 230, 230)); y = 0
for r in rows:
    S.paste(r, (0, y)); y += r.height + 4
S.save(out); print(out, S.size)
