"""side-by-side: python sbs.py out.png scale x0 y0 x1 y1 img1 [img2 ...] (labels = file names)"""
import sys, os
from PIL import Image, ImageDraw
out, sc = sys.argv[1], int(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3:7]); ims = sys.argv[7:]
w, h = (x1 - x0) * sc, (y1 - y0) * sc
P = Image.new('RGB', (len(ims) * (w + 10) - 10, h + 18), 'white'); d = ImageDraw.Draw(P)
for i, f in enumerate(ims):
    im = Image.open(f).convert('RGB').crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
    P.paste(im, (i * (w + 10), 18)); d.text((i * (w + 10) + 4, 3), os.path.relpath(f, os.path.dirname(os.path.dirname(f))) if '/' in f else f, fill='black')
P.save(out)
