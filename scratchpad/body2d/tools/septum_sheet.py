"""septum_sheet.py: every face plate and viseme (viseme over the neutral plate) around a face piece (default: the
septum), his original beside the piece-free plate, at 4x.
usage: python3 septum_sheet.py --orig ../app/rig --new ../under/face --out sheet.png [--box x0 y0 x1 y1]"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('--orig', required=True); ap.add_argument('--new', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--scale', type=int, default=4)
ap.add_argument('--box', type=int, nargs=4, default=[806, 408, 876, 458])
a = ap.parse_args()
P = (720, 224); M = (779, 423)
X0, Y0, X1, Y1 = a.box


def plate(path):
    return np.asarray(Image.open(path).convert('RGBA'))[Y0 - P[1]:Y1 - P[1], X0 - P[0]:X1 - P[0], :3]


def mouth(path, base):
    v = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    out = base.astype(float).copy()
    for y in range(Y0, Y1):
        vy = y - M[1]
        if not 0 <= vy < v.shape[0]:
            continue
        for x in range(X0, X1):
            vx = x - M[0]
            if 0 <= vx < v.shape[1]:
                al = v[vy, vx, 3] / 255
                out[y - Y0, x - X0] = out[y - Y0, x - X0] * (1 - al) + v[vy, vx, :3] * al
    return np.round(out).astype(np.uint8)


tiles = [(f, plate(os.path.join(a.orig, 'plates', f)), plate(os.path.join(a.new, 'plates', f)))
         for f in sorted(os.listdir(os.path.join(a.new, 'plates')))]
bo = plate(os.path.join(a.orig, 'plates', 'neutral.png')); bn = plate(os.path.join(a.new, 'plates', 'neutral.png'))
tiles += [('viseme ' + f, mouth(os.path.join(a.orig, 'mouths', f), bo), mouth(os.path.join(a.new, 'mouths', f), bn))
          for f in sorted(os.listdir(os.path.join(a.new, 'mouths')))]
S = a.scale; w = (X1 - X0) * S; h = (Y1 - Y0) * S; cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (2 * w + 12), rows * (h + 16)), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, (nm, o, n) in enumerate(tiles):
    r, c = divmod(i, cols)
    x = c * (2 * w + 12); y = r * (h + 16)
    sheet.paste(Image.fromarray(o).resize((w, h), Image.NEAREST), (x, y + 14))
    sheet.paste(Image.fromarray(n).resize((w, h), Image.NEAREST), (x + w + 2, y + 14))
    d.text((x + 2, y + 1), nm, fill=(255, 255, 255))
sheet.save(a.out)
