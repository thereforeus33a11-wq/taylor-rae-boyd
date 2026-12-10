"""Build the v2 clothed turnaround sheet. Same method as turnaround/_sheet_work/tools/sheet.py
(feathered silhouette paste on the views' own background grey, guide rows of the front view),
but it takes explicit file paths so the v2 singles can be used.
usage: sheet_v2.py OUT.png 'Title' crown,chin,shoulder,waist,crotch,knee,sole 'footnote' VIEW=PATH ..."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TOOLS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/_sheet_work/tools'
sys.path.insert(0, TOOLS)
from measure2 import figure

LABELS = {'front': 'FRONT 0°', 'hisleft': 'HIS LEFT 90°', 'back': 'BACK 180°', 'hisright': 'HIS RIGHT 270°'}
GUIDE_NAMES = ['crown', 'chin', 'shoulder', 'waist', 'crotch', 'knee', 'sole']
FONT_B = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_R = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'

out, title = sys.argv[1], sys.argv[2]
guides = [int(v) for v in sys.argv[3].split(',')]
note = sys.argv[4]
views = [a.split('=', 1) for a in sys.argv[5:]]
MARGIN_X, LEFT, RIGHT, HEAD, FOOT = 70, 210, 70, 210, 150

panels = []
for v, p in views:
    a, d, fig, y0, y1, x0, x1 = figure(p)
    im = Image.open(p).convert('RGB')
    m = Image.fromarray((fig * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(9))
    panels.append(dict(v=v, label=LABELS[v], im=im, mask=m, crown=y0, sole=y1,
                       cx0=max(0, x0 - MARGIN_X), cx1=min(im.width, x1 + MARGIN_X)))

H_img = panels[0]['im'].height
bgs = []
for P in panels:
    a = np.asarray(P['im']).reshape(-1, 3); mm = np.asarray(P['mask']).reshape(-1)
    bgs.append(np.median(a[(mm == 0)][::97], axis=0))
BG = tuple(int(round(c)) for c in np.median(np.array(bgs), axis=0))

W = LEFT + sum(P['cx1'] - P['cx0'] for P in panels) + RIGHT
H = HEAD + H_img + FOOT
canvas = Image.new('RGB', (W, H), BG)
x = LEFT
for P in panels:
    crop = P['im'].crop((P['cx0'], 0, P['cx1'], H_img))
    mcrop = P['mask'].crop((P['cx0'], 0, P['cx1'], H_img))
    canvas.paste(crop, (x, HEAD), mcrop)
    P['x'] = x; P['w'] = P['cx1'] - P['cx0']
    x += P['w']

over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(over)
LINE = (52, 72, 120, 150)
fs = ImageFont.truetype(FONT_R, 30)
for name, y in zip(GUIDE_NAMES, guides):
    yy = HEAD + y
    od.line((LEFT - 20, yy, W - RIGHT + 30, yy), fill=LINE, width=2)
canvas = Image.alpha_composite(canvas.convert('RGBA'), over).convert('RGB')
d = ImageDraw.Draw(canvas)
for name, y in zip(GUIDE_NAMES, guides):
    yy = HEAD + y
    tb = d.textbbox((0, 0), name, font=fs)
    d.text((LEFT - 30 - (tb[2] - tb[0]), yy - (tb[3] - tb[1]) // 2 - tb[1]), name, font=fs, fill=(52, 64, 96))

ft = ImageFont.truetype(FONT_B, 74)
d.text((LEFT, 70), title, font=ft, fill=(34, 34, 40))
fl = ImageFont.truetype(FONT_B, 46)
for P in panels:
    tb = d.textbbox((0, 0), P['label'], font=fl)
    tw = tb[2] - tb[0]
    d.text((P['x'] + (P['w'] - tw) // 2, HEAD + H_img + 30), P['label'], font=fl, fill=(34, 34, 40))
fn = ImageFont.truetype(FONT_R, 26)
d.text((LEFT, H - 52), note, font=fn, fill=(70, 70, 80))
canvas.save(out, optimize=True)
print(out, canvas.size, 'bg', BG, [(P['v'], P['x'], P['w'], P['crown'], P['sole']) for P in panels])
