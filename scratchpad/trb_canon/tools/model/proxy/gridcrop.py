import sys
from common import *


def gridcrop(k, box, s=3, step=10, col=(0, 140, 255)):
    c = img(k).crop(box).resize(((box[2] - box[0]) * s, (box[3] - box[1]) * s), Image.NEAREST)
    d = ImageDraw.Draw(c)
    for x in range((box[0] // step + 1) * step, box[2], step):
        X = (x - box[0]) * s
        L = 10 if x % 50 == 0 else 4
        d.line([(X, 0), (X, L)], fill=col); d.line([(X, c.height - L), (X, c.height)], fill=col)
        if x % 50 == 0: d.text((X + 2, 10), str(x), fill=col)
    for y in range((box[1] // step + 1) * step, box[3], step):
        Y = (y - box[1]) * s
        L = 10 if y % 50 == 0 else 4
        d.line([(0, Y), (L, Y)], fill=col); d.line([(c.width - L, Y), (c.width, Y)], fill=col)
        if y % 50 == 0: d.text((12, Y + 1), str(y), fill=col)
    return c


def sheet(items, out, s=3):
    ims = [(n, gridcrop(k, b, s)) for n, k, b in items]
    Hh = max(i.height for _, i in ims) + 14
    Ww = sum(i.width for _, i in ims) + 6 * (len(ims) + 1)
    S2 = Image.new('RGB', (Ww, Hh), (255, 255, 255)); d = ImageDraw.Draw(S2); x = 6
    for n, i in ims:
        S2.paste(i, (x, 14)); d.text((x, 1), n, fill=(0, 0, 0)); x += i.width + 6
    S2.save(out)
    return S2.size


if __name__ == '__main__':
    # usage: gridcrop.py out.png scale name:view:x0,y0,x1,y1 ...
    out = sys.argv[1]; s = int(sys.argv[2]); items = []
    for a in sys.argv[3:]:
        n, k, b = a.split(':'); items.append((n, k, tuple(int(v) for v in b.split(','))))
    print(sheet(items, out, s))
