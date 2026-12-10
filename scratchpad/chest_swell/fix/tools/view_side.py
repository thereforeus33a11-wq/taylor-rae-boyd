import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '.')
import side_build as SB
S = SB.S
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
def crop_set(view, items, box, sc, out, contour=False):
    tiles = []
    for lab, p in items:
        im = Image.open(p).convert('RGB')
        c = im.crop(box).resize((int((box[2] - box[0]) * sc), int((box[3] - box[1]) * sc)), Image.LANCZOS)
        if contour:
            a = np.asarray(im).astype(float)
            ys, cx, *_ = SB.profile(a, view)
            d = ImageDraw.Draw(c)
            (xA, yA), (xB, yB) = SB.CHORD_ORIG[view]
            d.line([((xA - box[0]) * sc, (yA - box[1]) * sc), ((xB - box[0]) * sc, (yB - box[1]) * sc)], fill=(40, 80, 255), width=1)
        t = Image.new('RGB', (c.width, c.height + 26), (250, 250, 248)); t.paste(c, (0, 26))
        ImageDraw.Draw(t).text((4, 3), lab, font=F, fill=(20, 20, 20)); tiles.append(t)
    W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
    o = Image.new('RGB', (W, tiles[0].height), (250, 250, 248)); x = 0
    for t in tiles: o.paste(t, (x, 0)); x += t.width + 8
    o.save(out); print(out, o.size)
if __name__ == '__main__':
    pass
