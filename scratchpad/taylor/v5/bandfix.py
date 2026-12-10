"""Reshape the waist tan band into two tapered hip wedges (front view).
python v5/bandfix.py src dst xL xTl xTr xV xR [hip_h inner_h]"""
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
xL, xTl, xTr, xV, xR = map(int, sys.argv[3:8])
HH = float(sys.argv[8]) if len(sys.argv) > 8 else 36; IH = float(sys.argv[9]) if len(sys.argv) > 9 else 7
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
lum = (im * [0.3, 0.59, 0.11]).sum(-1)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
skin = (R - B > 30) & (R > 110) & (lum > 80)
bandlike = skin & (G / np.maximum(R, 1) > 0.745)
def med(v, k):
    p = np.pad(v, k // 2, mode='edge'); return np.array([np.median(p[i:i + k]) for i in range(len(v))])
X = np.arange(xL - 12, xR + 13)
yw = []
for x in X:
    v = np.nan
    for y in range(940, 1080):
        if lum[y, x] < 85 and B[y + 7, x] > R[y + 7, x] + 10 and B[y + 9, x] > R[y + 9, x] + 10: v = y; break
    yw.append(v)
yw = np.array(yw, float); ok = ~np.isnan(yw); yw = np.interp(X, X[ok], yw[ok]); yw = med(yw, 9)
k = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2); k /= k.sum(); yw = np.convolve(np.pad(yw, 12, mode='edge'), k, 'valid')
# old band top edge per column (first non-band run of 2 px scanning up from the ink)
old = []
for i, x in enumerate(X):
    y = int(yw[i]) - 1
    while y > yw[i] - 4 and not skin[y, x]: y -= 1        # skip ink/antialias
    n = 0; yy = y
    while yy > yw[i] - 60:
        if bandlike[yy, x] or not skin[yy, x]: yy -= 1; continue
        if not bandlike[yy - 1, x] and skin[yy - 1, x]: break
        yy -= 1
    old.append(yy + 1)
old = np.array(old, float)
oldm = med(old, 11)
# frac top edge: refine with lum interpolation is overkill; use the median-smoothed edge
def prof(s):
    s = np.clip(s, 0, 1); return IH + (HH - IH) * (1 - s) ** 1.6
newtop = np.full(len(X), np.inf)
for i, x in enumerate(X):
    if x < xTl: h = prof((x - xL) / (xTl - xL)) * np.clip((xTl - x) / 8, 0.45, 1)
    elif x >= xV: h = prof((xR - x) / (xR - xV))
    else: continue
    newtop[i] = yw[i] - h
# deltas: band minus tan, measured across rows just above/below the old edge
ds = []
for i, x in enumerate(X):
    if not (xL + 10 < x < xTl - 6 or xV + 6 < x < xR - 10): continue
    e = int(oldm[i])
    b = im[e + 2:e + 6, x]; t = im[e - 7:e - 3, x]
    if skin[e + 2:e + 6, x].all() and skin[e - 7:e - 3, x].all() and bandlike[e + 2:e + 6, x].all() and not bandlike[e - 7:e - 3, x].any():
        ds.append(b.mean(0) - t.mean(0))
import os
D = np.array(list(map(float, os.environ['BANDD'].split(','))), np.float32) if os.environ.get('BANDD') else np.median(ds, 0); print('delta', D, len(ds))
out = im.copy()
for i, x in enumerate(X):
    if xTl <= x <= xTr: continue
    lo = int(min(oldm[i], newtop[i] if np.isfinite(newtop[i]) else oldm[i])) - 3
    for y in range(lo, int(yw[i]) + 1):
        if not skin[y, x]: continue
        if oldm[i] < yw[i] - 1:
            e = int(round(oldm[i]))
            if e - 2 <= y <= e + 1 and skin[e - 5, x] and skin[min(e + 3, int(yw[i]) - 1), x]:
                lt, lb = lum[e - 5, x], lum[min(e + 3, int(yw[i]) - 1), x]
                oc = float(np.clip((lum[y, x] - lt) / (lb - lt), 0, 1)) if lb - lt > 8 else float(y >= e)
            else:
                oc = float(y >= e)
        else: oc = 0.0
        nc = np.clip(y + 1 - newtop[i], 0, 1) if np.isfinite(newtop[i]) else 0.0
        if abs(nc - oc) > 1e-3: out[y, x] = im[y, x] + D * (nc - oc)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
np.save(dst + '.yw.npy', np.stack([X, yw]))
