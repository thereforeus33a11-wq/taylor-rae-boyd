# copy the build into mouth/: full images (no metadata), 4x crops, change masks, compare sheets, T8 versions
import sys, os, json, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.path.dirname(HERE); DET = os.path.dirname(MD)
SRC = sys.argv[1]
base = np.array(Image.open(os.path.join(DET, 'v3', 'T7_E2.png')).convert('RGB'))
BOX = np.array(Image.open(os.path.join(MD, 'measure', 'box.png'))) > 0
def save(a, p): Image.fromarray(a).save(p)            # PIL writes IHDR/IDAT/IEND only when no info is passed
info = {}
ims = {}
for n in ('MA', 'MB'):
    a = np.array(Image.open(os.path.join(SRC, 'mouth_%s.png' % n)).convert('RGB'))
    d = np.any(a != base, 2)
    assert not (d & ~BOX).any()
    ims[n] = a
    save(a, os.path.join(MD, 'mouth_%s.png' % n))
    save((d * 255).astype(np.uint8), os.path.join(MD, 'mouth_%s_mask.png' % n))
    Image.fromarray(a).crop((896, 406, 1004, 472)).resize((432, 264), Image.LANCZOS).save(os.path.join(MD, 'mouth_%s_4x.png' % n))
    info[n] = int(d.sum())
    # same patch on the T8 files (identical to T7_E2 inside the box)
    for t in ('T8_E1', 'T8_E2'):
        b = np.array(Image.open(os.path.join(DET, 'v4', t + '.png')).convert('RGB'))
        assert not np.any(b[BOX] != base[BOX])
        b[d] = a[d]
        save(b, os.path.join(MD, '%s_%s.png' % (t, n)))
# compare sheets: T7_E2 | MA | MB
allim = [base, ims['MA'], ims['MB']]
for name, box, s in [('1x', (760, 200, 1180, 560), 1), ('2x', (850, 300, 1070, 510), 2), ('4x', (896, 406, 1004, 472), 4), ('8x', (902, 412, 1000, 466), 8)]:
    w, h = box[2] - box[0], box[3] - box[1]
    sh = Image.new('RGB', (3 * w * s + 16, h * s), (40, 40, 40))
    for i, a in enumerate(allim):
        sh.paste(Image.fromarray(a).crop(box).resize((w * s, h * s), Image.NEAREST if s == 8 else Image.LANCZOS), (i * (w * s + 8), 0))
    sh.save(os.path.join(MD, 'compare_now_MA_MB_%s.png' % name))
print(info)
