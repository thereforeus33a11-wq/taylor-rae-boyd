"""Annotated defect sheets for review r1 (design lens). Boxes are full-image 1x coords."""
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/review_r1_design/tools')
from sheets import *
F = T + 'fix16/face17/final/'
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
COMMON = [
    ('R1 chin/neck shadow', (752, 410, 848, 470), (255, 120, 0)),
    ('R2 blush hatch', (712, 288, 790, 336), (255, 0, 120)),
    ('R2', (815, 288, 895, 336), (255, 0, 120)),
    ('R3 fringe', (843, 434, 866, 443), (0, 150, 0)),
]
D = {
    'clothed': [('R0 visor end', (683, 156, 723, 227), (255, 0, 0)),
                ('R0 visor end', (876, 156, 918, 227), (255, 0, 0))] + COMMON,
    'bare': COMMON,
}
X0, Y0, X1, Y1 = 590, 10, 1040, 490
S = 2
for kind in ['clothed', 'bare']:
    im = Image.open(F + f'{kind}_v17face.png').convert('RGB').crop((X0, Y0, X1, Y1))
    im = im.resize((im.width * S, im.height * S), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for name, (a, b, c, e), col in D[kind]:
        bx = ((a - X0) * S, (b - Y0) * S, (c - X0) * S, (e - Y0) * S)
        d.rectangle(bx, outline=col, width=3)
        tx, ty = bx[0], max(0, bx[1] - 22)
        w = d.textlength(name, font=FS)
        d.rectangle((tx, ty, tx + w + 6, ty + 20), fill=(255, 255, 255))
        d.text((tx + 3, ty), name, fill=col, font=FS)
    d.rectangle((0, 0, 360, 24), fill=(255, 255, 255))
    d.text((4, 2), f'v17face r1 {kind} 2x: review r1 design defects', fill=(0, 0, 0), font=FONT)
    im.save(OUT + f'defects_{kind}_2x.png')

# verdict sheet: originals vs v17 at matched IOD, with the 5 V checks noted
tiles = [('ORIGINAL 7570699c (IOD 108)', O7570), ('ORIGINAL 33a7 middle (IOD 108)', O33a7),
         ('v17face r1 clothed', V17c), ('v17face r1 bare', V17b)]
g = {'h': [(137, (0, 160, 255)), (202, (0, 160, 255)), (409, (255, 0, 255))], 'v': [(240, (0, 200, 0))]}
s = grid(tiles, 4, guides=g)
d = ImageDraw.Draw(s)
H = s.height
s2 = Image.new('RGB', (s.width, H + 150), (255, 255, 255))
s2.paste(s, (0, 0))
d = ImageDraw.Draw(s2)
lines = [
    'Guides: blue = visor top/bottom at axis (v17 137/202 vs 7570 136/202, 33a7 138/202); magenta = v17 chin (409); green = axis.',
    'V1 visor size/height/crown cap: PASS (cap 49 px vs 44/53).  Visor END CAPS: FAIL (straight cuts, sharp corners = flat plaque, R0).',
    'V2 hair: PASS (pointed tips, cusps, loose strands, bangs between the eyes).  V3 brows thin + V2 notch on image-right brow: PASS.',
    'V4 freckles fine, blush strength = originals (cheek R-G +14 vs +10/+4): PASS; no diagonal blush hatch (R2, minor).',
    'V5 V chin PASS (jaw slope = originals; chin ~7 px lower, lower face ~6 % longer: tolerated).  Square-on (6 % rule): PASS.',
    'Chin cast shadow: FAIL (soft 15 px gradient only; originals have a crisp V cel shadow down the neck, R1).',
]
for i, t in enumerate(lines):
    d.text((8, H + 8 + i * 23), t, fill=(0, 0, 0), font=FONT)
s2.save(OUT + 'verdict_vs_originals_1x.png')
print('ok')
