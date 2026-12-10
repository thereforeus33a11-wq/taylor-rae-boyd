"""Annotated defect sheets for review round 0, on-model lens."""
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/'
OUT = T + 'review_r0_onmodel/'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
D = {
 'clothed': [
  ('D1', (755, 383, 845, 425), (255, 0, 0)),
  ('D2', (880, 150, 1012, 445), (255, 120, 0)),
  ('D3', (786, 66, 808, 94), (200, 0, 200)),
  ('D4', (714, 243, 762, 258), (0, 120, 255)),
  ('D4', (838, 243, 884, 258), (0, 120, 255)),
  ('D5', (725, 372, 745, 440), (0, 160, 0)),
  ('D5', (850, 352, 882, 440), (0, 160, 0)),
  ('D6', (822, 222, 842, 262), (255, 0, 120)),
  ('D8', (786, 306, 805, 335), (120, 60, 0)),
  ('D9', (696, 309, 710, 336), (0, 150, 150)),
  ('D9', (885, 319, 895, 341), (0, 150, 150)),
  ('D10', (636, 433, 656, 449), (90, 90, 90)),
  ('D11', (941, 373, 954, 395), (90, 90, 90)),
 ],
 'bare': [
  ('D1', (755, 383, 845, 425), (255, 0, 0)),
  ('D2', (880, 150, 1012, 445), (255, 120, 0)),
  ('D3', (786, 66, 808, 94), (200, 0, 200)),
  ('D4', (714, 243, 762, 258), (0, 120, 255)),
  ('D4', (838, 243, 884, 258), (0, 120, 255)),
  ('D5', (725, 372, 745, 440), (0, 160, 0)),
  ('D5', (850, 352, 882, 440), (0, 160, 0)),
  ('D6', (822, 222, 842, 262), (255, 0, 120)),
  ('D7', (750, 165, 842, 260), (160, 0, 255)),
  ('D8', (786, 306, 805, 335), (120, 60, 0)),
  ('D9', (696, 309, 710, 336), (0, 150, 150)),
  ('D9', (885, 319, 895, 341), (0, 150, 150)),
  ('D10', (636, 433, 656, 449), (90, 90, 90)),
  ('D11', (941, 373, 954, 395), (90, 90, 90)),
 ]}
X0, Y0, X1, Y1, S = 600, 0, 1030, 500, 2
for name, items in D.items():
    im = Image.open(T + name + '_v17face.png').convert('RGB').crop((X0, Y0, X1, Y1))
    im = im.resize((im.width * S, im.height * S), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for lab, (a, b, c, e), col in items:
        box = ((a - X0) * S, (b - Y0) * S, (c - X0) * S, (e - Y0) * S)
        d.rectangle(box, outline=col, width=3)
        tx, ty = box[0] + 2, max(0, box[1] - 22)
        d.rectangle((tx - 2, ty, tx + 12 * len(lab) + 6, ty + 21), fill='white')
        d.text((tx, ty), lab, fill=col, font=F)
    d.text((8, 8), 'v17face %s 2x, on-model review r0 (boxes in 1x image px)' % name, fill='black', font=F)
    im.save(OUT + 'defects_%s_2x.png' % name)
    print(name, im.size)
