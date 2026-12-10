import numpy as np
from util import *
img = load('s2_freck.png'); base = img.copy()
X0, X1, Y0, Y1 = 792, 853, 346, 366   # inclusive box
# 1) paint lit skin: per column, linear blend from rows 343-345 (top) to rows 367-369 (bottom)
for x in range(X0, X1 + 1):
    top = img[343:346, x].mean(0); bot = img[367:370, x].mean(0)
    for y in range(Y0, Y1 + 1):
        t = (y - 344) / (368 - 344)
        img[y, x] = top * (1 - t) + bot * t
# light texture match: add the tiny noise of neighbouring skin? (skin is smooth; skip)
ink = hexc('300A02'); white = hexc('F7F4F2')
# 2) fang fill
cv = Canvas(800, 344, 856, 368)
cv.poly([(839, 354), (846, 353), (843, 360)])
comp(img, cv, white)
# 3) mouth line, tapered: 1px ends, 2px middle
cv = Canvas(800, 344, 856, 368)
cv.stroke([(807, 357), (817, 356.0), (827, 355.0), (837, 354.0), (846, 353)], [0.8, 1.5, 2.0, 2.0, 1.7, 1.2], n=20)
comp(img, cv, ink)
# 4) 1px edge on the fang's left side only
cv = Canvas(800, 344, 856, 368)
cv.stroke([(839, 354), (841, 357), (843, 360)], [1.1, 1.0, 0.7], n=12)
comp(img, cv, ink)
save(img, 's3_mouth.png')
H, W = img.shape[:2]
reg = np.zeros((H, W), bool); reg[346:367, 792:854] = True
d = np.abs(img - base).max(2) > 0.5
print('changed', d.sum(), 'outside', (d & ~reg).sum())
