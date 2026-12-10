"""Matched-scale head sheet: every head de-rolled and scaled to IOD 108 (v17's), eye midpoint aligned."""
import math, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
OUT = T + 'fix16/face17/final/review_r0_onmodel/'
IOD = 108.0
EM = (799.5, 273.6)  # v17 eye midpoint
SRC = [
    ('v14 clothed', T + 'fix14/front/clothed_v14.png', None),
    ('v15face r1 clothed', T + 'fix15/front_face/clothed_v15face.png', None),
    ('v17face clothed', T + 'fix16/face17/final/clothed_v17face.png', None),
    ('v17face bare', T + 'fix16/face17/final/bare_v17face.png', None),
    ('ORIG 7570699c (de-rolled 3.3)', U + '7570699c-image.png', ((724.3, 313.1), (864.5, 321.3))),
    ('ORIG 682ff3a1 (de-rolled 10)', U + '682ff3a1-image.png', ((268.3, 354.0), (463.7, 388.7))),
]

def font(sz):
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)
    except Exception:
        return ImageFont.load_default()

def tile(path, eyes, win, s):
    im = Image.open(path).convert('RGB')
    if eyes is None:
        L, R = (745.5, 273.6), (853.5, 273.6)
        if 'v14' in path:
            L, R = None, None
    if eyes is None:
        # our own frame: same canvas, use v17 eye midpoint, scale 1
        cx, cy = EM; sc = 1.0; ang = 0.0
    else:
        (x1, y1), (x2, y2) = eyes
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        d = math.hypot(x2 - x1, y2 - y1); sc = IOD / d
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    im = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy), fillcolor=(255, 255, 255))
    x0, y0, x1_, y1_ = win  # relative to eye midpoint at IOD 108
    box = (cx + x0 / sc, cy + y0 / sc, cx + x1_ / sc, cy + y1_ / sc)
    c = im.crop(tuple(int(round(v)) for v in box))
    return c.resize((int((x1_ - x0) * s), int((y1_ - y0) * s)), Image.LANCZOS)

def sheet(win, s, name, guides=True, srcs=SRC):
    tiles = [(lab, tile(p, e, win, s)) for lab, p, e in srcs]
    W = sum(t.width for _, t in tiles) + 8 * (len(tiles) - 1)
    H = tiles[0][1].height + 30
    out = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(out); f = font(18)
    x = 0
    for lab, t in tiles:
        out.paste(t, (x, 30)); d.text((x + 4, 4), lab, fill='black', font=f)
        if guides:
            gd = ImageDraw.Draw(out)
            for yy, col in [(0, (0, 160, 255))]:
                py = 30 + int((yy - win[1]) * s)
                gd.line([(x, py), (x + t.width, py)], fill=col)
            px = x + int((0 - win[0]) * s)
            gd.line([(px, 30), (px, H)], fill=(0, 160, 255))
        x += t.width + 8
    out.save(OUT + name)
    print(name, out.size)

if __name__ == '__main__':
    sheet((-200, -260, 200, 230), 1, 'm1_matched_head_1x.png')
    sheet((-140, -110, 140, 150), 2, 'm2_matched_face_2x.png')
