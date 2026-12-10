"""Judge sheets: originals vs candidates at matching scale (IOD 108, eye mid at tile (240,274))."""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFont

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT = T + 'fix16/face17/judge_design/'
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception:
    FONT = ImageFont.load_default()

TW, TH = 480, 490
MID = (240.0, 274.0)
IOD = 108.0


def tile_from_original(path, e1, e2, flip=False):
    im = Image.open(path).convert('RGB')
    (x1, y1), (x2, y2) = e1, e2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.atan2(y2 - y1, x2 - x1)
    s = IOD / math.hypot(x2 - x1, y2 - y1)
    # output (u,v) -> input: rotate by ang, scale 1/s
    ca, sa = math.cos(ang), math.sin(ang)
    # input = M * (out - MID) + (mx,my) ; M = R(ang)/s
    a = ca / s; b = -sa / s; c = mx - a * MID[0] - b * MID[1]
    d = sa / s; e = ca / s; f = my - d * MID[0] - e * MID[1]
    t = im.transform((TW, TH), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)
    if flip:
        t = t.transpose(Image.FLIP_LEFT_RIGHT)
    return t


def tile_ours(path):
    im = Image.open(path).convert('RGB')
    # eye mid in ours ~ (799.5, 273.75)
    x0 = int(round(799.5 - MID[0]))
    return im.crop((x0, 0, x0 + TW, TH))


def label(img, txt):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 8 + 10 * len(txt), 22), fill=(255, 255, 255))
    d.text((4, 2), txt, fill=(0, 0, 0), font=FONT)
    return img


def grid(tiles, cols, scale=1, guides=False):
    rows = (len(tiles) + cols - 1) // cols
    W, H = tiles[0][1].size
    W, H = W * scale, H * scale
    sheet = Image.new('RGB', (cols * (W + 6), rows * (H + 6)), (255, 255, 255))
    for i, (name, t) in enumerate(tiles):
        t2 = t.resize((W, H), Image.LANCZOS if scale < 1 else Image.NEAREST) if scale != 1 else t.copy()
        if guides:
            dd = ImageDraw.Draw(t2)
            for gy in guides:
                dd.line((0, gy * scale, W, gy * scale), fill=(0, 140, 255), width=1)
            dd.line((MID[0] * scale, 0, MID[0] * scale, H), fill=(0, 200, 0), width=1)
        label(t2, name)
        sheet.paste(t2, ((i % cols) * (W + 6), (i // cols) * (H + 6)))
    return sheet


O7570 = tile_from_original(U + '7570699c-image.png', (724.4, 313.2), (864.4, 321.5))
O33a7 = tile_from_original(U + '33a7fbe2-image.jpg', (375.1, 496.8), (448.5, 500.7))

kind = sys.argv[1] if len(sys.argv) > 1 else 'clothed'
cands = [('v14', T + f'fix14/front/{kind}_v14.png'),
         ('v15face r1', T + f'fix15/front_face/{kind}_v15face.png'),
         ('A', T + f'fix16/face17/A/{kind}_v17face.png'),
         ('B', T + f'fix16/face17/B/{kind}_v17face.png'),
         ('C', T + f'fix16/face17/C/{kind}_v17face.png')]
ours = [(n, tile_ours(p)) for n, p in cands]
tiles = [('OG 7570699c', O7570), ('OG 33a7 mid', O33a7)] + ours
# 1x and with guides
g = grid(tiles, 4)
g.save(OUT + f'{kind}_1x_matched.png')
g = grid(tiles, 4, guides=[90, 140, 205, 274, 440])
g.save(OUT + f'{kind}_1x_matched_guides.png')
# 2x upper head: visor/brows/bangs region (tile y 60..330, x 80..400)
def crop_upper(t):
    return t.crop((90, 80, 390, 330))
up = [(n, crop_upper(t)) for n, t in [('OG 7570699c', O7570)] + ours[2:]]
grid(up, 2, scale=2).save(OUT + f'{kind}_upper_2x.png')
# 3x brow zone
def crop_brow(t):
    return t.crop((140, 185, 360, 300))
br = [(n, crop_brow(t)) for n, t in [('OG 7570699c', O7570)] + ours[2:]]
grid(br, 2, scale=3).save(OUT + f'{kind}_brows_3x.png')
# 3x cheeks / freckles / nose / mouth
def crop_mid(t):
    return t.crop((120, 270, 370, 420))
md = [(n, crop_mid(t)) for n, t in [('OG 33a7 mid', O33a7)] + ours]
grid(md, 3, scale=2).save(OUT + f'{kind}_cheeks_2x.png')
# lower head: chin, neck, hair bottom
def crop_low(t):
    return t.crop((0, 330, 480, 490))
lo = [(n, crop_low(t)) for n, t in [('OG 7570699c', O7570), ('OG 33a7 mid', O33a7)] + ours]
grid(lo, 2, scale=1).save(OUT + f'{kind}_lower_1x.png')
print('ok')
