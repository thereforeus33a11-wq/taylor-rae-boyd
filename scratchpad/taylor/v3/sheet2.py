import sys, os
from PIL import Image, ImageDraw
out, H, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
tiles = []
for f in files:
    im = Image.open(f).convert("RGB"); w = int(im.width * H / im.height)
    t = Image.new("RGB", (w, H + 18), "white"); t.paste(im.resize((w, H), Image.LANCZOS), (0, 18))
    ImageDraw.Draw(t).text((4, 3), os.path.basename(f).replace(".png", "")[-30:], fill="black"); tiles.append(t)
per = 4; rows = [tiles[i:i + per] for i in range(0, len(tiles), per)]
W = max(sum(t.width for t in r) for r in rows)
s = Image.new("RGB", (W, len(rows) * (H + 18)), "white")
for ri, r in enumerate(rows):
    x = 0
    for t in r: s.paste(t, (x, ri * (H + 18))); x += t.width
s.save(out, quality=90)
