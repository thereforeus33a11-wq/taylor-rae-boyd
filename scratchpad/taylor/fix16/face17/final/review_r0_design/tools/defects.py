"""Annotated defect sheets for review r0 (design lens). Boxes are full-image 1x coords."""
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/review_r0_design/tools')
from sheets import *
F = T + 'fix16/face17/final/'
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
D = {
 'clothed': [
  ('D1', (752, 380, 846, 424), (255, 0, 0)),
  ('D2', (763, 396, 836, 470), (255, 120, 0)),
  ('D3', (724, 370, 744, 434), (200, 0, 200)),
  ('D3', (860, 370, 884, 434), (200, 0, 200)),
  ('D4', (890, 200, 1020, 440), (0, 90, 255)),
  ('D6', (724, 243, 778, 258), (0, 170, 0)),
  ('D6', (822, 243, 878, 258), (0, 170, 0)),
  ('D7', (718, 222, 775, 241), (0, 160, 160)),
  ('D7', (824, 220, 880, 240), (0, 160, 160)),
  ('D8', (700, 307, 714, 336), (120, 60, 0)),
  ('D8', (884, 315, 897, 338), (120, 60, 0)),
  ('D9', (712, 288, 790, 336), (255, 0, 120)),
  ('D9', (815, 288, 895, 336), (255, 0, 120)),
 ],
 'bare': [
  ('D1', (752, 380, 846, 424), (255, 0, 0)),
  ('D2', (763, 396, 836, 470), (255, 120, 0)),
  ('D3', (724, 370, 744, 434), (200, 0, 200)),
  ('D3', (860, 370, 884, 434), (200, 0, 200)),
  ('D4', (890, 200, 1020, 440), (0, 90, 255)),
  ('D5', (800, 165, 827, 219), (255, 0, 0)),
  ('D5b', (744, 166, 800, 232), (255, 160, 0)),
  ('D6', (724, 243, 778, 258), (0, 170, 0)),
  ('D6', (822, 243, 878, 258), (0, 170, 0)),
  ('D7', (718, 222, 775, 241), (0, 160, 160)),
  ('D7', (824, 220, 880, 240), (0, 160, 160)),
  ('D8', (700, 307, 714, 336), (120, 60, 0)),
  ('D8', (884, 315, 897, 338), (120, 60, 0)),
 ]}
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
    d.rectangle((0, 0, 330, 24), fill=(255, 255, 255))
    d.text((4, 2), f'v17face {kind} 2x: review r0 design defects', fill=(0, 0, 0), font=FONT)
    im.save(OUT + f'defects_{kind}_2x.png')
print('ok')
