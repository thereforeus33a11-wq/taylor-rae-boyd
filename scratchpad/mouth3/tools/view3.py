"""Views for round 3: mouth_4x (base vs option), face crops, lineup. Writes only under mouth3/ or /dev/shm/m3b."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
OUT = SCR + '/mouth3'
BASE = SCR + '/fly_closed/final/clothed_front.png'
NAMES = {'R1': 'R1 sly toothy smirk', 'R2': 'R2 wide knowing smile', 'R3': 'R3 bitchy sneer', 'R4': 'R4 taunting grin',
         'R2e': 'R2e smile + smiling eyes', 'base': 'current'}


def safe(p):
    rp = os.path.realpath(p)
    assert rp.startswith(os.path.realpath(OUT) + '/') or rp.startswith('/dev/shm/m3b'), rp
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    return rp


def label(im, txt):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 * len(txt) + 10, 16), fill=(0, 0, 0)); d.text((4, 2), txt, fill=(255, 255, 0))
    return im


def mouth4x(opt_path, out_path, box=(792, 436, 892, 482), k=4, name=''):
    b = Image.open(BASE).convert('RGB').crop(box); o = Image.open(opt_path).convert('RGB').crop(box)
    w, h = b.size
    canvas = Image.new('RGB', (w * k * 2 + 8, h * k), (40, 40, 40))
    canvas.paste(label(b.resize((w * k, h * k), Image.NEAREST), 'current'), (0, 0))
    canvas.paste(label(o.resize((w * k, h * k), Image.NEAREST), name), (w * k + 8, 0))
    canvas.save(safe(out_path))


def lineup(keys, out_path, face=(712, 300, 972, 520), k=2, thumb_h=600):
    ims = [('base', BASE)] + [(kk, OUT + '/options/%s/front.png' % kk) for kk in keys]
    faces, thumbs = [], []
    for kk, p in ims:
        im = Image.open(p).convert('RGB')
        f = im.crop(face); f = f.resize((f.width * k, f.height * k), Image.LANCZOS)
        faces.append(label(f, NAMES.get(kk, kk)))
        t = im.resize((int(im.width * thumb_h / im.height), thumb_h), Image.LANCZOS)
        thumbs.append(label(t, NAMES.get(kk, kk)))
    fw, fh = faces[0].size; tw, th = thumbs[0].size
    n = len(ims)
    cols = 3
    rows = (n + cols - 1) // cols
    W = cols * fw + (cols - 1) * 6
    Hh = rows * fh + (rows - 1) * 6 + 10 + th
    canvas = Image.new('RGB', (max(W, n * tw + (n - 1) * 6), Hh), (30, 30, 30))
    for i, f in enumerate(faces):
        canvas.paste(f, ((i % cols) * (fw + 6), (i // cols) * (fh + 6)))
    yb = rows * fh + (rows - 1) * 6 + 10
    for i, t in enumerate(thumbs):
        canvas.paste(t, (i * (tw + 6), yb))
    canvas.save(safe(out_path), quality=92)


if __name__ == '__main__':
    pass
