import numpy as np, cv2, pickle
from freck_lib import *
img = load('s1_nose.png'); base = img.copy()
med, skin = skin_median(img)
comps, d = components(img, med)
H, W = img.shape[:2]
full_med = img.copy(); full_med[Y0:Y1, X0:X1] = med
dfull = np.zeros((H, W), np.float32); dfull[Y0:Y1, X0:X1] = d

def dot_mask(i):
    c = comps[i]
    m = np.zeros((H, W), bool); m[c['ys'], c['xs']] = True
    m2 = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    m2 &= (dfull > 4)
    return m | m2

def ratio_patch(i):
    m = dot_mask(i)
    ys, xs = np.where(m)
    r = img[ys, xs] / np.maximum(full_med[ys, xs], 1)
    return ys, xs, np.clip(r, 0, 1)

DELETE = [57, 70, 66, 71, 111, 116]
MOVES = {49: (11, 0), 96: (13, 1), 72: (27, 7), 117: (14, 1),     # right cheek clumps
         105: (5, -2), 132: (5, -2)}                                # left cheek clumps
# new dots: (x, y, template_id) — templates are existing dots copied as darkening ratios
NEW_R = [(849, 313, 115), (851, 315, 51), (858, 312, 112), (867, 314, 87), (869, 312, 85),
         (884, 313, 73), (887, 316, 42), (893, 312, 131), (855, 318, 75), (871, 319, 53),
         (889, 320, 98), (862, 323, 41), (880, 325, 115)]
NEW_L = [(745, 317, 133), (749, 319, 61), (743, 321, 85), (752, 322, 78), (747, 324, 115)]
out = img.copy()
# delete + move sources
for i in DELETE + list(MOVES.keys()):
    m = dot_mask(i)
    out[m] = full_med[m]
# stamp moved dots
def stamp(i, dx, dy):
    ys, xs, r = ratio_patch(i)
    ty, tx = ys + dy, xs + dx
    cur = out[ty, tx]; cl = full_med[ty, tx]
    # combine with any existing darkening at destination: take the darker
    out[ty, tx] = np.minimum(cur, cl * r)
for i, (dx, dy) in MOVES.items():
    stamp(i, dx, dy)
for (x, y, t) in NEW_R + NEW_L:
    c = comps[t]
    stamp(t, int(round(x - c['cx'])), int(round(y - c['cy'])))
save(out, 's2_freck.png')
reg = np.zeros((H, W), bool); reg[278:330, 735:905] = True
dd = np.abs(out - base).max(2) > 0
print('changed', dd.sum(), 'outside', (dd & ~reg).sum())
