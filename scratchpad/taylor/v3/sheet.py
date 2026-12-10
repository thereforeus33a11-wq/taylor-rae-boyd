"""Contact sheet: python sheet.py out.jpg img1 img2 ... (each scaled to 380 px tall, labelled)."""
import sys, os
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
H = 600; tiles = []
for f in files:
    im = Image.open(f).convert("RGB"); w = int(im.width * H / im.height)
    t = Image.new("RGB", (w, H + 22), "white"); t.paste(im.resize((w, H), Image.LANCZOS), (0, 22))
    ImageDraw.Draw(t).text((4, 4), os.path.basename(f).replace(".png", "")[-34:], fill="black")
    tiles.append(t)
per = 6; rows = [tiles[i:i + per] for i in range(0, len(tiles), per)]
W = max(sum(t.width for t in r) for r in rows)
sheet = Image.new("RGB", (W, len(rows) * (H + 22)), "white")
for ri, r in enumerate(rows):
    x = 0
    for t in r: sheet.paste(t, (x, ri * (H + 22))); x += t.width
sheet.save(out, quality=88)
