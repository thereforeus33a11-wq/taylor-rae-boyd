"""Side-view check sheet: v14 herleft bare with v14 contour, target P1 lines, belly; TR levelled at the same HH."""
import sys
from PIL import Image, ImageDraw
import numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/target/tools')
import geom17 as g
ROOT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT = ROOT + '/fix17/chest_study/verify_skeptic/'
S = 2
x0, y0, x1, y1 = 600, 500, 800, 800
im = Image.open(ROOT + '/fix14/herleft/bare_v14.png').convert('RGB')
a = np.asarray(im).astype(int)
bg = a[600, 300]
crop = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS)
crop = Image.blend(crop, Image.new('RGB', crop.size, 'white'), 0.35)
d = ImageDraw.Draw(crop)
P = lambda x, y: ((x - x0) * S, (y - y0) * S)
# v14 front contour (traced: first non-background pixel from the left)
cont = []
for y in range(540, 790, 2):
    row = a[y, 560:900]
    i = int(np.argmax(np.abs(row - bg).sum(1) > 60))
    cont.append(P(560 + i, y))
d.line(cont, fill=(0, 120, 255), width=2)
# target P1 lower pole + ribs
d.line([P(*p) for p in g.HL_LOWER] + [P(*p) for p in g.HL_RIBS_P1], fill=(230, 0, 180), width=2)
d.line([P(*p) for p in g.HL_UPPER], fill=(230, 0, 180), width=2)
# apex and belly verticals
for x, col, lab in [(663, (0, 0, 0), 'apex x663'), (660, (200, 0, 0), 'belly x660 (y736-752)')]:
    d.line([P(x, 520), P(x, 790)], fill=col, width=1)
d.text(P(603, 505), 'apex x663 (black)  belly x660 (red)', fill=(0, 0, 0))
d.ellipse([P(676 - 2, 648 - 2), P(676 + 2, 648 + 2)], outline=(0, 120, 255), width=2)
d.text(P(700, 650), 'v14 fold (676,648): 13 px behind apex', fill=(0, 90, 200))
d.ellipse([P(690 - 2, 640 - 2), P(690 + 2, 640 + 2)], outline=(230, 0, 180), width=2)
d.text(P(700, 630), 'target fold (690,640): 27 behind apex', fill=(200, 0, 150))
d.text(P(670, 760), 'belly 3 px AHEAD of the nipple apex', fill=(200, 0, 0))
d.text(P(603, 790 - 8), 'blue = v14 contour, pink = target P1', fill=(0, 0, 0))
# TR levelled (R25), far breast, scaled to HH 333
tr = Image.open('/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/9a2d88df-image.jpg').convert('RGB')
tr = tr.crop((1380, 300, 2380, 1300)).rotate(25, center=(1880 - 1380, 800 - 300), resample=Image.BICUBIC, fillcolor='white')
k = 333 / 404.0
# R25 frame crop around far breast: nipple R25 (1717,765) -> local (337,465)
c2 = tr.crop((1560 - 1380, 600 - 300, 1980 - 1380, 1080 - 300))
c2 = c2.resize((int(c2.width * k * S * 0.5), int(c2.height * k * S * 0.5)), Image.LANCZOS)
sheet = Image.new('RGB', (crop.width + c2.width + 30, max(crop.height, c2.height) + 60), 'white')
sheet.paste(crop, (0, 40)); sheet.paste(c2, (crop.width + 30, 40))
ds = ImageDraw.Draw(sheet)
ds.text((4, 4), 'OURS herleft bare v14 + target P1 (2x, x600-800 y500-800)', fill=(0, 0, 0))
ds.text((crop.width + 34, 4), 'ORIGINAL 9a2d88df TR, levelled 25 deg, at HH333 (1x)', fill=(0, 0, 0))
ds.text((crop.width + 34, 18), 'far breast (image left) is turned ~18 deg: its edge is mostly its SIDE, not its depth', fill=(0, 0, 0))
sheet.save(OUT + 'side_check.jpg', quality=82)
print(sheet.size)
