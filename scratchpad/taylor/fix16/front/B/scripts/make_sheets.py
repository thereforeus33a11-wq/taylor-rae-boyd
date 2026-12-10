#!/usr/bin/env python3
"""make_sheets.py - review pictures for B's result (no change to any image).

Writes in B/:
  compare_head_3x_{clothed,bare}.png   head close-up at 3x, nearest-neighbour:
                                       v14 | B v16face | v15face
  compare_figure.png                   whole figures (clothed row, bare row):
                                       v14 | B v16face | v15face
  guides_{clothed,bare}.png            B v16face head at 3x with the centre line x 800,
                                       the eye line, the iris centres, nose tip, mouth
                                       ends, chin, both face outlines and the image-left
                                       outline mirrored about x 800 (jaw mirror).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

HEAD = (640, 50, 960, 470)


def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def labelled(im, text, sz=28):
    W, H = im.size
    out = Image.new('RGB', (W, H + sz + 16), 'white')
    out.paste(im, (0, sz + 16))
    ImageDraw.Draw(out).text((10, 6), text, fill=(0, 0, 0), font=font(sz))
    return out


def row(ims, gap=12):
    W = sum(i.size[0] for i in ims) + gap * (len(ims) - 1)
    H = max(i.size[1] for i in ims)
    out = Image.new('RGB', (W, H), 'white')
    x = 0
    for i in ims:
        out.paste(i, (x, 0)); x += i.size[0] + gap
    return out


def head3x(path, s=3):
    im = Image.open(path).convert('RGB').crop(HEAD)
    return im.resize((im.size[0] * s, im.size[1] * s), Image.NEAREST)


def guides(img_path, lm_path, out_path, s=3):
    lm = jload(lm_path)
    im = head3x(img_path, s)
    d = ImageDraw.Draw(im)
    X = lambda x: (x - HEAD[0] + 0.5) * s
    Yy = lambda y: (y - HEAD[1] + 0.5) * s
    H = im.size[1]
    d.line([(X(800), 0), (X(800), H)], fill=(255, 0, 255), width=2)
    ey = 0.5 * (lm['iris_L']['c'][1] + lm['iris_R']['c'][1])
    d.line([(X(690), Yy(ey)), (X(910), Yy(ey))], fill=(0, 200, 255), width=2)
    for k in ('iris_L', 'iris_R'):
        cx, cy = lm[k]['c']
        r = lm[k]['w'] / 2 * s
        d.ellipse([X(cx) - r, Yy(cy) - r, X(cx) + r, Yy(cy) + r], outline=(255, 230, 0), width=2)
        d.ellipse([X(cx) - 4, Yy(cy) - 4, X(cx) + 4, Yy(cy) + 4], fill=(255, 230, 0))
    my = lm['mouth']['L'][1]
    d.line([(X(lm['mouth']['L'][0]), Yy(my)), (X(lm['mouth']['R'][0]), Yy(lm['mouth']['R'][1]))], fill=(0, 255, 120), width=2)
    for p, c in ((lm['nose']['tip'], (255, 60, 60)), (lm['chin'], (255, 60, 60))):
        d.ellipse([X(p[0]) - 5, Yy(p[1]) - 5, X(p[0]) + 5, Yy(p[1]) + 5], outline=c, width=2)
    L = [(X(x), Yy(y)) for x, y in lm['face_L']]
    R = [(X(x), Yy(y)) for x, y in lm['face_R']]
    Lm = [(X(1600 - x), Yy(y)) for x, y in lm['face_L']]
    d.line(L, fill=(0, 220, 0), width=2)
    d.line(R, fill=(40, 120, 255), width=2)
    for i in range(0, len(Lm) - 1, 2):          # dashed mirror of the image-left outline
        d.line([Lm[i], Lm[i + 1]], fill=(255, 140, 0), width=2)
    for y in range(int(lm['mouth']['L'][1]), int(lm['chin'][1]), 10):
        d.line([(X(700), Yy(y)), (X(705), Yy(y))], fill=(120, 120, 120), width=1)
    key = ['magenta: axis x 800 | cyan: eye line y %.1f | yellow: irises | green line: mouth' % ey,
           'red circles: nose tip, chin | green / blue: face outline L / R',
           'orange dashes: the L outline mirrored about x 800 (jaw mirror)']
    out = labelled(im, os.path.basename(img_path), 26)
    out2 = Image.new('RGB', (out.size[0], out.size[1] + 76), 'white')
    out2.paste(out, (0, 0))
    for i, t in enumerate(key):
        ImageDraw.Draw(out2).text((10, out.size[1] + 6 + 22 * i), t, fill=(0, 0, 0), font=font(16))
    out2.save(out_path)


def main():
    v14 = {'clothed': V14C, 'bare': V14B}
    v15 = {'clothed': V15C, 'bare': V15B}
    mine = {k: os.path.join(BDIR, '%s_v16face.png' % k) for k in v14}
    for k in v14:
        r = row([labelled(head3x(v14[k]), 'v14 (%s)' % k), labelled(head3x(mine[k]), 'B v16face (%s)' % k),
                 labelled(head3x(v15[k]), 'v15face (%s)' % k)])
        r.save(os.path.join(BDIR, 'compare_head_3x_%s.png' % k))
    rows = []
    for k in v14:
        ims = []
        for name, p in (('v14', v14[k]), ('B v16face', mine[k]), ('v15face', v15[k])):
            im = Image.open(p).convert('RGB')
            im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
            ims.append(labelled(im, '%s (%s)' % (name, k), 24))
        rows.append(row(ims))
    W = max(r.size[0] for r in rows)
    out = Image.new('RGB', (W, sum(r.size[1] for r in rows) + 12), 'white')
    out.paste(rows[0], (0, 0)); out.paste(rows[1], (0, rows[0].size[1] + 12))
    out.save(os.path.join(BDIR, 'compare_figure.png'))
    for k in v14:
        guides(mine[k], os.path.join(BDIR, 'landmarks_%s.json' % k), os.path.join(BDIR, 'guides_%s.png' % k))
    print('sheets written')


if __name__ == '__main__':
    main()
