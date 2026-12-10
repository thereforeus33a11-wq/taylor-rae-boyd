"""levels/compare.png: flat | s1 | s2 | s3 | old, same crops (front chest, his-left chest), at 1x and half scale."""
import json
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
L = S + '/chest_swell/levels/'
CAN = S + '/venice_help/turnaround/final/'; OLD = S + '/venice_help/turnaround/final_bust_pre8dec/'
m = json.load(open(L + 'measure.json'))
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
fT, fH, fS = ImageFont.truetype(F, 26), ImageFont.truetype(F, 19), ImageFont.truetype(F, 15)
COLS = [('flat (canon)', CAN), ('s1', L + 's1/'), ('s2', L + 's2/'), ('s3', L + 's3/'), ('old bust (pre 8 Dec)', OLD)]
def path(base, view):
    return base + ('clothed_%s.png' % view if base in (CAN, OLD) else '%s.png' % view)
CROP = {'front': (650, 600, 1030, 860), 'hisleft': (520, 560, 900, 880)}   # both 380 px wide
def sub(tag):
    hl = m['hisleft'][{'flat (canon)': 'flat', 'old bust (pre 8 Dec)': 'old'}.get(tag, tag)]
    fr = m['front'][{'flat (canon)': 'flat', 'old bust (pre 8 Dec)': 'old'}.get(tag, tag)]
    return 'side bow %.0f px | front width %d px' % (hl['bow_perp'], fr['width790'])
GAP, CW = 14, 380
W = 5 * CW + 6 * GAP
rows = [('1x', 1.0), ('half scale', 0.5)]
H = 60 + sum(int(70 + (260 + 320) * s + 3 * GAP) for _, s in rows) + 20
img = Image.new('RGB', (W, H), (250, 250, 248)); d = ImageDraw.Draw(img)
d.text((GAP, 14), 'Taylor, clothed: chest swell levels (front and his left, same crops)', font=fT, fill=(20, 20, 20))
y = 60
for rname, sc in rows:
    d.text((GAP, y), rname, font=fH, fill=(90, 40, 40)); y += 28
    for i, (tag, base) in enumerate(COLS):
        x = GAP + i * (CW + GAP)
        d.text((x, y), tag, font=fH, fill=(20, 20, 20))
        d.text((x, y + 22), sub(tag), font=fS, fill=(70, 70, 70))
    y += 48
    if sc == 1.0:
        for view in ('front', 'hisleft'):
            box = CROP[view]; hh = box[3] - box[1]
            for i, (tag, base) in enumerate(COLS):
                img.paste(Image.open(path(base, view)).convert('RGB').crop(box), (GAP + i * (CW + GAP), y))
            y += hh + GAP
    else:   # half scale: front and his left side by side in each column
        hh = 0
        for i, (tag, base) in enumerate(COLS):
            x = GAP + i * (CW + GAP)
            for j, view in enumerate(('front', 'hisleft')):
                box = CROP[view]
                im = Image.open(path(base, view)).convert('RGB').crop(box)
                im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
                img.paste(im, (x + j * (im.width), y)); hh = max(hh, im.height)
        y += hh + GAP
    y += GAP
img = img.crop((0, 0, W, y + 6))
img.save(L + 'compare.png')
print(img.size)
