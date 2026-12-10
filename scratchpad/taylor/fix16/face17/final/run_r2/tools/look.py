"""look.py - crop helper: look.py out.png scale x0 y0 x1 y1 img1 [img2 ...] (side by side, labelled)."""
import sys
from PIL import Image, ImageDraw
out, sc = sys.argv[1], float(sys.argv[2])
x0, y0, x1, y1 = map(int, sys.argv[3:7])
ims = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST if sc >= 2 else Image.LANCZOS)
    ims.append((p.split('/')[-2] + '/' + p.split('/')[-1], im))
W = sum(i.width for _, i in ims) + 6 * (len(ims) - 1)
H = ims[0][1].height + 16
sh = Image.new('RGB', (W, H), (255, 255, 255))
d = ImageDraw.Draw(sh)
x = 0
for n, i in ims:
    sh.paste(i, (x, 16)); d.text((x + 2, 2), n[-40:], fill=(0, 0, 0)); x += i.width + 6
sh.save(out)
