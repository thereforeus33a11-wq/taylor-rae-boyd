#!/usr/bin/env python3
"""preview_face.py - quick offline face compose (the rig.js face rules, no WebGL) of a look rig, for iterating.
   python3 -I preview_face.py RIGDIR OUT.jpg"""
import sys, json, os
import numpy as np
from PIL import Image
R, OUT = sys.argv[1], sys.argv[2]
M = json.load(open(os.path.join(R, 'rig.json')))
px0, py0, px1, py1 = M['plate_box']; mx0, my0 = M['mouth_box'][:2]
body = np.array(Image.open(os.path.join(R, 'body.jpg')).convert('RGB')).astype(np.float32)
L = lambda n: np.array(Image.open(os.path.join(R, n)).convert('RGBA')).astype(np.float32) / 255.0
def over(dst, src, ox=0, oy=0, a=1.0):
    h, w = src.shape[:2]
    al = src[..., 3:] * a
    dst[oy:oy + h, ox:ox + w] = dst[oy:oy + h, ox:ox + w] * (1 - al) + src[..., :3] * 255 * al
def face(expr='neutral', lids=None, blink=0, gaze=(0, 0), mouth=None):
    fc = np.zeros((py1 - py0, px1 - px0, 4), np.float32)
    canvas = body[py0:py1, px0:px1].copy()
    pl = L('plates/%s.png' % expr); over(canvas, pl)
    src = M['plates'][expr]['iris']; opn = 'plates/%s_open.png' % expr
    if expr == 'neutral' and lids:
        over(canvas, L('plates/eye_%s.png' % lids)); src = M['eyes'][lids]['iris']; opn = 'plates/eye_%s_open.png' % lids
    om = L(opn)[..., 3]
    sz = M['iris']['size'] * M['iris']['scale']
    for k in 'LR':
        if k not in src: continue
        c = src[k]; sp = L('iris_%s.png' % k)
        x0 = int(round(c[0] + gaze[0] - sz / 2 - px0)); y0 = int(round(c[1] + gaze[1] - sz / 2 - py0))
        sub = sp.copy(); sub[..., 3] *= om[y0:y0 + sp.shape[0], x0:x0 + sp.shape[1]]
        over(canvas, sub, x0, y0)
    if blink > 0 and expr != 'laugh':
        n = 'plates/closed_%s.png' % expr if expr in M['closed'] else 'plates/eye_closed.png'
        over(canvas, L(n), a=blink)
    if mouth:
        over(canvas, L('mouths/%s.png' % mouth), mx0 - px0, my0 - py0)
    over(canvas, L('hair_front.png'))
    return canvas
cases = [('neutral', {}), ('neutral', {'blink': 1}), ('neutral', {'blink': .5}), ('neutral', {'lids': 'half'}), ('neutral', {'lids': 'wide'}),
         ('neutral', {'mouth': 'talk'}), ('neutral', {'mouth': 'A'}), ('neutral', {'mouth': 'E'}), ('neutral', {'mouth': 'O'}), ('neutral', {'mouth': 'U'}),
         ('neutral', {'mouth': 'F'}), ('neutral', {'gaze': (-4, 0)}), ('neutral', {'gaze': (4, 0)})] + \
        [(e, {}) for e in ['smile', 'smug', 'annoyed', 'pout', 'sad', 'worried', 'think', 'angry', 'shy', 'grin', 'laugh', 'surprised']] + [('smile', {'blink': 1}), ('angry', {'blink': 1})]
tiles = []
for e, kw in cases:
    f = face(e, **kw)
    # crop around the eyes + mouth, 3x nearest
    h, w = f.shape[:2]
    c = f[int(h * 0.22):int(h * 0.88), int(w * 0.1):int(w * 0.92)]
    t = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((c.shape[1] * 2, c.shape[0] * 2), Image.LANCZOS)
    tiles.append(np.array(t))
W = 6
rows = []
for i in range(0, len(tiles), W):
    r = tiles[i:i + W]; r += [np.zeros_like(tiles[0])] * (W - len(r)); rows.append(np.concatenate(r, 1))
Image.fromarray(np.concatenate(rows, 0)).save(OUT, quality=88)
print(OUT, [e + ('' if not kw else str(kw)) for e, kw in cases])
