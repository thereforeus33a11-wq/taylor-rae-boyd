#!/usr/bin/env python3
"""sbs.py out x0 y0 x1 y1 scale img1 [img2 ...] : side by side crops, nearest, with tick marks every 10 px."""
import sys
from PIL import Image, ImageDraw


def sbs(out, box, sc, paths, labels=None, step=10):
    x0, y0, x1, y1 = box
    ims = []
    for i, p in enumerate(paths):
        im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
        P = Image.new('RGB', (im.width + 30, im.height + 30), 'white')
        P.paste(im, (30, 30))
        d = ImageDraw.Draw(P)
        for x in range((x0 // step + 1) * step, x1, step):
            X = 30 + (x - x0) * sc
            d.line([(X, 22), (X, 30)], fill=(255, 0, 255) if x % 50 == 0 else (0, 120, 255))
            if x % (step * 2) == 0:
                d.text((X + 1, 12), str(x), fill='black')
        for y in range((y0 // step + 1) * step, y1, step):
            Y = 30 + (y - y0) * sc
            d.line([(22, Y), (30, Y)], fill=(255, 0, 255) if y % 50 == 0 else (0, 120, 255))
            if y % (step * 2) == 0:
                d.text((0, Y - 5), str(y), fill='black')
        lab = labels[i] if labels else p.split('/')[-1]
        d.text((32, 0), lab, fill='black')
        ims.append(P)
    W = sum(i.width for i in ims) + 8 * (len(ims) - 1)
    H = max(i.height for i in ims)
    O = Image.new('RGB', (W, H), 'white')
    x = 0
    for i in ims:
        O.paste(i, (x, 0)); x += i.width + 8
    O.save(out)


if __name__ == '__main__':
    out = sys.argv[1]
    box = tuple(map(int, sys.argv[2:6]))
    sc = int(sys.argv[6])
    sbs(out, box, sc, sys.argv[7:])
