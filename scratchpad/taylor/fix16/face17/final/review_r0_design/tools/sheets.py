"""Review r0 design sheets: originals vs v17face at matched IOD (108) with eye-mid at tile (240,274)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT = T + 'fix16/face17/final/review_r0_design/'
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
TW, TH = 480, 490
MID = (240.0, 274.0)
IOD = 108.0

def tile_og(path, e1, e2):
    im = Image.open(path).convert('RGB')
    (x1, y1), (x2, y2) = e1, e2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.atan2(y2 - y1, x2 - x1)
    s = IOD / math.hypot(x2 - x1, y2 - y1)
    ca, sa = math.cos(ang), math.sin(ang)
    a = ca / s; b = -sa / s; c = mx - a * MID[0] - b * MID[1]
    d = sa / s; e = ca / s; f = my - d * MID[0] - e * MID[1]
    return im.transform((TW, TH), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)

def tile_ours(path, mid=(799.5, 273.6), scale=1.0):
    im = Image.open(path).convert('RGB')
    x0 = int(round(mid[0] - MID[0])); y0 = int(round(mid[1] - MID[1]))
    return im.crop((x0, y0, x0 + TW, y0 + TH))

def label(img, txt):
    d = ImageDraw.Draw(img)
    w = d.textlength(txt, font=FONT)
    d.rectangle((0, 0, w + 8, 20), fill=(255, 255, 255))
    d.text((4, 2), txt, fill=(0, 0, 0), font=FONT)
    return img

def grid(tiles, cols, scale=1, guides=None, crop=None, resample=Image.LANCZOS):
    ts = []
    for n, t in tiles:
        if crop: t = t.crop(crop)
        if scale != 1: t = t.resize((int(t.width * scale), int(t.height * scale)), resample)
        else: t = t.copy()
        if guides:
            dd = ImageDraw.Draw(t)
            ox, oy = (crop[0], crop[1]) if crop else (0, 0)
            for gy, col in guides.get('h', []):
                y = (gy - oy) * scale; dd.line((0, y, t.width, y), fill=col, width=1)
            for gx, col in guides.get('v', []):
                x = (gx - ox) * scale; dd.line((x, 0, x, t.height), fill=col, width=1)
        label(t, n); ts.append(t)
    W, H = ts[0].size
    rows = (len(ts) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W + 6), rows * (H + 6)), (255, 255, 255))
    for i, t in enumerate(ts):
        sheet.paste(t, ((i % cols) * (W + 6), (i // cols) * (H + 6)))
    return sheet

O7570 = tile_og(U + '7570699c-image.png', (724.3, 313.1), (864.5, 321.4))
O33a7 = tile_og(U + '33a7fbe2-image.jpg', (375.1, 496.8), (448.5, 500.7))
V14c = tile_ours(T + 'fix14/front/clothed_v14.png', (801.0, 270.6))
V15c = tile_ours(T + 'fix15/front_face/clothed_v15face.png')
V15c2 = tile_ours(T + 'fix15/front_face/clothed_v15face_r2.png')
V17c = tile_ours(T + 'fix16/face17/final/clothed_v17face.png')
V17b = tile_ours(T + 'fix16/face17/final/bare_v17face.png')
V14b = tile_ours(T + 'fix14/front/bare_v14.png', (801.0, 270.6))
V15b = tile_ours(T + 'fix15/front_face/bare_v15face.png')
ALL = dict(O7570=O7570, O33a7=O33a7, V14c=V14c, V15c=V15c, V15c2=V15c2, V17c=V17c, V17b=V17b, V14b=V14b, V15b=V15b)
