import numpy as np
from util import *
img = load('../Q13.png'); base = img.copy()
L = lum(img)
# 1) erase the nose-line top where it joins the hair strand line (y295-299)
erase = np.zeros(L.shape, bool)
for y in range(295, 300):
    erase[y, 799:801] = True
# valid fill sources: skin, not dark, in a local window
valid = (L > 150) & (img[..., 0] > 190) & (img[..., 1] / np.maximum(img[..., 0], 1) < 0.8)
img = fill_from_neighbors(img, erase, valid, win=7)
# 2) recolour upper nose line y300-314 to interior brown #3D1C13, thin to ~1px, taper the top
newink = hexc('3D1C13'); oldink = hexc('1e0400')
blk = hexc('1c0300')
for y in range(300, 316):
    xs = list(range(795, 803))
    row = img[y, 795:803]
    # skin ref: median of light pixels in the row window 792..806 excluding the highlight
    cand = [img[y, x] for x in list(range(792, 797)) + list(range(801, 807)) if lum(img[y, x]) > 150 and lum(img[y, x]) < 200]
    S = np.median(np.array(cand), axis=0)
    lS = lum(S); lI = lum(oldink)
    al = np.clip((lS - lum(row)) / (lS - lI), 0, 1)
    # only the line pixels (x 797..801)
    for i, x in enumerate(xs):
        if x < 797 or x > 801: al[i] = 0
    tot = al.sum()
    target = {300: 0.35, 301: 0.6, 302: 0.85}.get(y, 1.0)
    if tot > 0:
        sc = min(1.0, target / tot) if y <= 312 else min(1.0, 1.25 / tot)
        al = np.clip(al * sc, 0, 1)
    t = np.clip((y - 312) / 3.0, 0, 1)   # 312 -> brown, 315 -> black
    ink = newink * (1 - t) + blk * t
    for i, x in enumerate(xs):
        if al[i] > 0.02 or (797 <= x <= 801):
            img[y, x] = S * (1 - al[i]) + ink * al[i]
save(img, 's1_nose.png')
reg = np.zeros(L.shape, bool); reg[270:336, 794:809] = True
d = np.abs(img - base).max(2) > 0
print('changed px', d.sum(), 'outside region', (d & ~reg).sum())
