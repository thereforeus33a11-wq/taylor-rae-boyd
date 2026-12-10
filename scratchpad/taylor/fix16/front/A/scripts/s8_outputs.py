"""Step 8: final files, compares and the guides overlay.

Writes in A/:
  clothed_v16face.png, bare_v16face.png      the results (1696x2528)
  compare_head3x_<v>.png      3x head close-up: v14 | v16face (A) | v15face
  compare_figure.png          whole figure: v14 | v16face, clothed and bare
  guides_<v>.png              3x head with centre line x = 800, eye line
                              (through the iris centres), and the image-left
                              face outline mirrored onto the right (cyan)
                              over the measured right outline (magenta).
"""
import json
import shutil
import numpy as np
from PIL import Image, ImageDraw
from common import *

HEAD = (640, 60, 960, 500)


def crop3(a, box=HEAD, sc=3):
    x0, y0, x1, y1 = box
    return Image.fromarray(np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(
        ((x1 - x0) * sc, (y1 - y0) * sc), Image.LANCZOS)


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 8 * len(text) + 12, 22], fill='white')
    d.text((6, 5), text, fill='black')
    return im


def row(ims, gap=12):
    W = sum(i.width for i in ims) + gap * (len(ims) - 1)
    H = max(i.height for i in ims)
    P = Image.new('RGB', (W, H), 'white')
    x = 0
    for i in ims:
        P.paste(i, (x, 0))
        x += i.width + gap
    return P


def main():
    for v in ('clothed', 'bare'):
        shutil.copy(f'{WORK}/cand_{v}.png', f'{A}/{v}_v16face.png')
    for v in ('clothed', 'bare'):
        o, m, f = load(V14[v]), load(f'{A}/{v}_v16face.png'), load(V15[v])
        row([label(crop3(o), 'v14'), label(crop3(m), 'v16face (A)'), label(crop3(f), 'v15face')]).save(
            f'{A}/compare_head3x_{v}.png')
    # whole figure, half size
    ims = []
    for v in ('clothed', 'bare'):
        for nm, a in (('v14 ' + v, load(V14[v])), ('v16face ' + v, load(f'{A}/{v}_v16face.png'))):
            im = Image.fromarray(a.astype(np.uint8)).resize((848, 1264), Image.LANCZOS)
            ims.append(label(im, nm))
    row(ims).save(f'{A}/compare_figure.png')
    # guides
    for v in ('clothed', 'bare'):
        a = load(f'{A}/{v}_v16face.png')
        lm = json.load(open(f'{WORK}/lm_{v}.json'))
        sc = 3
        x0, y0, x1, y1 = HEAD
        im = crop3(a)
        d = ImageDraw.Draw(im)
        P = lambda x, y: ((x - x0 + 0.5) * sc, (y - y0 + 0.5) * sc)
        d.line([P(800, y0), P(800, y1)], fill=(255, 0, 255), width=1)
        cL, cR = lm['iris_L']['c'], lm['iris_R']['c']
        d.line([P(660, cL[1]), P(940, cR[1])], fill=(255, 220, 0), width=1)
        for c in (cL, cR):
            d.ellipse([P(c[0] - 2, c[1] - 2), P(c[0] + 2, c[1] + 2)], outline=(255, 220, 0), width=2)
        fL = np.array(lm['face_L'])
        fR = np.array(lm['face_R'])
        mir = np.stack([1600.0 - fL[:, 0], fL[:, 1]], 1)
        d.line([P(*p) for p in fR], fill=(255, 0, 255), width=2)
        d.line([P(*p) for p in mir], fill=(0, 220, 255), width=1)
        d.line([P(*p) for p in fL], fill=(0, 220, 255), width=1)
        for k in ('nose', 'mouth'):
            for p in lm[k].values():
                d.ellipse([P(p[0] - 1.5, p[1] - 1.5), P(p[0] + 1.5, p[1] + 1.5)], outline=(0, 255, 0), width=2)
        ch = lm['chin']
        d.ellipse([P(ch[0] - 2, ch[1] - 2), P(ch[0] + 2, ch[1] + 2)], outline=(255, 0, 0), width=2)
        label(im, 'guides %s: centre x=800 (magenta), eye line (yellow), L outline + its mirror (cyan) over R outline (magenta)' % v)
        im.save(f'{A}/guides_{v}.png')


if __name__ == '__main__':
    main()
