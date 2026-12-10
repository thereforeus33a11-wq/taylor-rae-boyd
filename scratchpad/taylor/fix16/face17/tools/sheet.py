#!/usr/bin/env python3
"""sheet.py - side-by-side zoom sheets for looking at results.

  python sheet.py OUT.png --box x0 y0 x1 y1 --scale 3 IMG1[:label] IMG2[:label] ...
Nearest-neighbour upscale (so pixels are seen as they are), labels on top.
Use --lanczos for a smooth upscale. --cols N wraps into rows.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

def font(sz=16):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()

def make(out, box, scale, items, cols=None, lanczos=False, gap=8, top=22):
    tiles = []
    for it in items:
        if ':' in it and not it.endswith('.png'):
            p, lab = it.rsplit(':', 1)
        elif ':' in it.split('/')[-1]:
            p, lab = it.rsplit(':', 1)
        else:
            p, lab = it, it.split('/')[-1].replace('.png', '')
        im = Image.open(p).convert('RGB').crop(tuple(box))
        w, h = im.size
        im = im.resize((w * scale, h * scale), Image.LANCZOS if lanczos else Image.NEAREST)
        tiles.append((im, lab))
    cols = cols or len(tiles)
    rows = (len(tiles) + cols - 1) // cols
    tw, th = tiles[0][0].size
    S = Image.new('RGB', (cols * tw + (cols - 1) * gap, rows * (th + top) + (rows - 1) * gap), 'white')
    d = ImageDraw.Draw(S)
    f = font()
    for i, (im, lab) in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = c * (tw + gap), r * (th + top + gap)
        S.paste(im, (x, y + top))
        d.text((x + 4, y + 2), lab, fill='black', font=f)
    S.save(out)
    return S

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--box', nargs=4, type=int, required=True)
    ap.add_argument('--scale', type=int, default=3)
    ap.add_argument('--cols', type=int, default=None)
    ap.add_argument('--lanczos', action='store_true')
    ap.add_argument('items', nargs='+')
    a = ap.parse_args()
    make(a.out, a.box, a.scale, a.items, a.cols, a.lanczos)
