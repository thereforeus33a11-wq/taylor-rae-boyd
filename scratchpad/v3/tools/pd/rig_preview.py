# rig_preview.py: before | after strips at 3x for processed plates and mouth sprites (RGB, alpha ignored).
# usage: python3 rig_preview.py OUTDIR PREVIEW.png [name ...]   (name = plates/smile, mouths/A, ...)
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from pd_common import RIG, safe_out
out, dst = sys.argv[1], sys.argv[2]; names = sys.argv[3:]
rj = json.load(open(RIG + '/rig.json'))
rows = []
for n in names:
    kind = n.split('/')[0]
    a = Image.open('%s/%s.png' % (RIG, n)).convert('RGB'); b = Image.open('%s/%s.png' % (out, n)).convert('RGB')
    if kind == 'plates':
        ox, oy = rj['plate_box'][:2]; box = (900 - ox, 292 - oy, 940 - ox, 346 - oy); box2 = (806 - ox, 414 - oy, 876 - ox, 498 - oy)
        crops = [im.crop(bx) for im in (a, b) for bx in (box2, box)]
        crops = [crops[0], crops[2], crops[1], crops[3]]
    else:
        ox, oy = rj['mouth_box'][:2]; box2 = (806 - ox, 0, 876 - ox, 498 - oy)
        crops = [a.crop(box2), b.crop(box2)]
    z = 3; crops = [c.resize((c.width * z, c.height * z), Image.LANCZOS) for c in crops]
    W = sum(c.width for c in crops) + 6 * len(crops); H = max(c.height for c in crops) + 16
    R = Image.new('RGB', (W, H), (28, 28, 30)); d = ImageDraw.Draw(R); x = 0
    for i, c in enumerate(crops):
        R.paste(c, (x, 16)); d.text((x + 2, 2), ('before ' if i % 2 == 0 else 'after ') + n, fill=(235, 200, 90)); x += c.width + 6
    rows.append(R)
W = max(r.width for r in rows); S = Image.new('RGB', (W, sum(r.height for r in rows)), (28, 28, 30)); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(safe_out(dst), optimize=True); print(dst, S.size)
