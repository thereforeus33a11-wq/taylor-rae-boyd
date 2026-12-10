"""Annotated defect sheets for v17face round-1 on-model review (boxes in 1x image px)."""
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/'
OUT = T + 'review_r1_onmodel/'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
DEF = [  # id, box, colour, images
 ('R1', (782, 279, 806, 313), (230, 0, 0), 'cb'),
 ('R2', (698, 292, 720, 350), (255, 120, 0), 'cb'),
 ('R2m', (880, 292, 896, 350), (255, 120, 0), 'cb'),
 ('R3', (776, 357, 824, 369), (0, 140, 0), 'cb'),
 ('R4', (791, 310, 806, 340), (140, 0, 200), 'cb'),
 ('R5', (828, 221, 886, 241), (0, 90, 230), 'cb'),
 ('R6', (645, 258, 714, 345), (0, 170, 170), 'cb'),
 ('R7', (620, 433, 654, 447), (120, 120, 0), 'c'),
 ('R8', (881, 243, 893, 258), (200, 0, 120), 'cb'),
 ('R9', (960, 375, 1015, 432), (90, 90, 90), 'cb'),
]
x0, y0, x1, y1, s = 590, 0, 1030, 490, 2
for key, fn in (('c', 'clothed_v17face.png'), ('b', 'bare_v17face.png')):
    im = Image.open(T + fn).convert('RGB').crop((x0, y0, x1, y1)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.LANCZOS)
    out = Image.new('RGB', (im.width, im.height + 30), 'white'); out.paste(im, (0, 30))
    d = ImageDraw.Draw(out)
    d.text((6, 6), f'v17face {"clothed" if key=="c" else "bare"} 2x - on-model review r1 (boxes = 1x px; R2m = mirror reference)', fill='black', font=F)
    for i, (bx, col, imgs) in [(k, (b, c, m)) for k, b, c, m in DEF]:
        if key not in imgs: continue
        X0, Y0, X1, Y1 = [(v - o) * s for v, o in zip(bx, (x0, y0, x0, y0))]
        Y0 += 30; Y1 += 30
        d.rectangle([X0, Y0, X1, Y1], outline=col, width=2)
        d.text((X0 + 2, Y0 - 15 if Y0 > 46 else Y1 + 2), i, fill=col, font=FS)
    out.save(OUT + f'defects_{"clothed" if key=="c" else "bare"}_2x.png'); print('saved', key, out.size)
