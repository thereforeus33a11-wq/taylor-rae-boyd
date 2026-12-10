"""Matched-scale sheets: each head de-rolled, scaled to IOD 108.6 (v17), eye midpoint aligned."""
import math, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
OUT = T + 'fix16/face17/final/review_r1_onmodel/'
IOD = 108.6
EYES = {
 'v14': ((749.2, 275.3), (852.7, 266.1)),
 'v15r1': ((745.6, 274.5), (854.0, 274.5)),
 'v15r2': ((745.4, 274.1), (853.8, 274.1)),
 'v17': ((745.2, 273.6), (853.8, 273.6)),
 '7570': ((724.2, 313.2), (864.4, 321.2)),
 '682': ((268.3, 354.1), (463.6, 388.8)),
}
SRC = [
 ('v14 clothed', T + 'fix14/front/clothed_v14.png', 'v14'),
 ('v15face r2 clothed', T + 'fix15/front_face/clothed_v15face_r2.png', 'v15r2'),
 ('v17face clothed', T + 'fix16/face17/final/clothed_v17face.png', 'v17'),
 ('v17face bare', T + 'fix16/face17/final/bare_v17face.png', 'v17'),
 ('ORIG 7570699c', U + '7570699c-image.png', '7570'),
 ('ORIG 682ff3a1', U + '682ff3a1-image.png', '682'),
]
def font(sz):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)
    except Exception: return ImageFont.load_default()
def tile(path, key, win, s, derolled=True):
    im = Image.open(path).convert('RGB')
    (x1, y1), (x2, y2) = EYES[key]
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    sc = IOD / math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1)) if derolled else 0
    im = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy), fillcolor=(255, 255, 255))
    x0, y0, x1_, y1_ = win
    box = (cx + x0 / sc, cy + y0 / sc, cx + x1_ / sc, cy + y1_ / sc)
    c = im.crop(tuple(int(round(v)) for v in box))
    return c.resize((int((x1_ - x0) * s), int((y1_ - y0) * s)), Image.LANCZOS)
def sheet(win, s, name, srcs=SRC, hl=(), vl=(0,)):
    tiles = [(lab, tile(p, k, win, s)) for lab, p, k in srcs]
    W = sum(t.width for _, t in tiles) + 8 * (len(tiles) - 1)
    H = tiles[0][1].height + 26
    out = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(out); f = font(15)
    x = 0
    for lab, t in tiles:
        out.paste(t, (x, 26)); d.text((x + 4, 4), lab, fill='black', font=f)
        for yy in hl:
            py = 26 + int((yy - win[1]) * s); d.line([(x, py), (x + t.width, py)], fill=(0, 160, 255))
        for xx in vl:
            px = x + int((xx - win[0]) * s); d.line([(px, 26), (px, H)], fill=(0, 160, 255))
        x += t.width + 8
    out.save(OUT + name); print(name, out.size)
if __name__ == '__main__':
    # y relative to eye midpoint; v17: crown ~ -174, chin +136
    sheet((-200, -275, 200, 230), 1, 's1_matched_head_1x.png', hl=(0, 136, -42, -123))
    sheet((-150, -190, 150, 150), 2, 's2_matched_face_2x.png', hl=(0, 136))
