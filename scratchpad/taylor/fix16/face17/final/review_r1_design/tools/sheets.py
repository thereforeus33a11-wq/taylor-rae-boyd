"""Review r1 design sheets: originals vs v17face (r1) at matched IOD (108), eye-mid at tile (240,274)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT = T + 'fix16/face17/final/review_r1_design/'
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
TW, TH = 480, 490
MID = (240.0, 274.0)
IOD = 108.0


def tile_og(path, e1, e2, iod=IOD, mid=MID, tw=TW, th=TH):
    im = Image.open(path).convert('RGB')
    (x1, y1), (x2, y2) = e1, e2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.atan2(y2 - y1, x2 - x1)
    s = iod / math.hypot(x2 - x1, y2 - y1)
    ca, sa = math.cos(ang), math.sin(ang)
    a = ca / s; b = -sa / s; c = mx - a * mid[0] - b * mid[1]
    d = sa / s; e = ca / s; f = my - d * mid[0] - e * mid[1]
    return im.transform((tw, th), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)


def tile_ours(path, mid=(799.5, 273.6), tw=TW, th=TH, tmid=MID):
    im = Image.open(path).convert('RGB')
    x0 = int(round(mid[0] - tmid[0])); y0 = int(round(mid[1] - tmid[1]))
    return im.crop((x0, y0, x0 + tw, y0 + th))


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


O7570 = tile_og(U + '7570699c-image.png', (724.3, 313.1), (864.5, 321.3))
O33a7 = tile_og(U + '33a7fbe2-image.jpg', (375.0, 496.8), (448.5, 500.5))
O682 = tile_og(U + '682ff3a1-image.png', (272, 350), (462, 388))
V14c = tile_ours(T + 'fix14/front/clothed_v14.png', (801.0, 270.6))
V14b = tile_ours(T + 'fix14/front/bare_v14.png', (801.0, 270.6))
V15c = tile_ours(T + 'fix15/front_face/clothed_v15face.png')
V15b = tile_ours(T + 'fix15/front_face/bare_v15face.png')
V17c = tile_ours(T + 'fix16/face17/final/clothed_v17face.png')
V17b = tile_ours(T + 'fix16/face17/final/bare_v17face.png')
V17c0 = tile_ours(T + 'fix16/face17/final/prev_r0/clothed_v17face.png') if __import__('os').path.exists(T + 'fix16/face17/final/prev_r0/clothed_v17face.png') else None

if __name__ == '__main__':
    s = grid([('ORIGINAL 7570699c (IOD-matched)', O7570), ('ORIGINAL 33a7 middle', O33a7), ('ORIGINAL 682ff3a1 (3/4, de-rolled)', O682),
              ('v14 clothed', V14c), ('v15face r1 clothed', V15c), ('v17face r1 clothed', V17c),
              ('v17face r1 bare', V17b), ('v15face r1 bare', V15b), ('v14 bare', V14b)], 3)
    s.save(OUT + 's1_matched_IOD_1x.png')
