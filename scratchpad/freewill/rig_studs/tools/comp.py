# Minimal compositor for the mouth area of his rig (mirrors js/rig.js composeFace for the parts that touch the mouth).
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

def load(rig):
    M = json.load(open(os.path.join(rig, 'rig.json')))
    body = Image.open(os.path.join(rig, M['body'])).convert('RGBA')
    return M, body

def face(rig, M, body, expr, mouth=None, amt=1.0, overlay=None, blink=1.0):
    px0, py0, px1, py1 = M['plate_box']
    mx0, my0, _, _ = M['mouth_box']
    base = body.crop((px0, py0, px1, py1))
    pl = Image.open(os.path.join(rig, f'plates/{expr}.png')).convert('RGBA')
    out = Image.alpha_composite(base, pl)
    if overlay:
        ov = Image.open(os.path.join(rig, f'plates/{overlay}.png')).convert('RGBA')
        a = np.array(ov); a[..., 3] = (a[..., 3] * blink).astype(np.uint8)
        out = Image.alpha_composite(out, Image.fromarray(a))
    if mouth:
        m = Image.open(os.path.join(rig, f'mouths/{mouth}.png')).convert('RGBA')
        a = np.array(m).astype(np.float32); a[..., 3] *= amt
        layer = Image.new('RGBA', out.size, (0, 0, 0, 0))
        layer.paste(Image.fromarray(a.astype(np.uint8)), (mx0 - px0, my0 - py0))
        out = Image.alpha_composite(out, layer)
    hf = Image.open(os.path.join(rig, 'hair_front.png')).convert('RGBA')
    out = Image.alpha_composite(out, hf)
    return out.convert('RGB')

def tile(img, box, scale, label):
    c = img.crop(box).resize(((box[2]-box[0])*scale, (box[3]-box[1])*scale), Image.NEAREST)
    t = Image.new('RGB', (c.width, c.height + 18), (30, 30, 30))
    t.paste(c, (0, 18))
    ImageDraw.Draw(t).text((4, 3), label, fill=(255, 255, 160))
    return t

def sheet(tiles, cols, title):
    w = max(t.width for t in tiles); h = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (cols * (w + 4) + 4, rows * (h + 4) + 4 + 22), (12, 12, 12))
    ImageDraw.Draw(S).text((6, 5), title, fill=(255, 255, 255))
    for i, t in enumerate(tiles):
        S.paste(t, (4 + (i % cols) * (w + 4), 26 + (i // cols) * (h + 4)))
    return S
