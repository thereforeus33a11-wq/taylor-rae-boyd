"""Narrow the legs of a back view to match the front's leg widths, row by row.
python legwarp.py src dst ref  (ref = front view). Widths are compared in units of hair-top-to-sole height."""
import sys, numpy as np, cv2
from PIL import Image
src, dst, ref = sys.argv[1:4]
def load(p):
    x = np.asarray(Image.open(p).convert('RGB')).astype(np.float32); bg = np.median(x[5:40, 5:40].reshape(-1, 3), 0)
    m = np.abs(x - bg).sum(2) > 45; rows = m.sum(1); top = np.where(rows > 150)[0][0]; sole = np.where(rows > 0)[0][-1]
    return x, m, top, sole, bg
def legs(m, y, W):
    xs = np.where(m[y])[0]
    if len(xs) == 0: return []
    segs = []; s = xs[0]; prev = xs[0]
    for v in xs[1:]:
        if v > prev + 3: segs.append((s, prev)); s = v
        prev = v
    segs.append((s, prev)); segs = [g for g in segs if g[1] - g[0] > 15]
    segs.sort(key=lambda g: abs((g[0] + g[1]) / 2 - W / 2))
    return sorted(segs[:2])
a, m, top, sole, bg = load(src); r, mr, rtop, rsole, _ = load(ref)
H, W = m.shape; Hs = sole - top; Hr = rsole - rtop
f0, f1 = 0.50, 0.97
fs = np.linspace(f0, f1, 200); ratio = []
for f in fs:
    lb = legs(m, int(top + f * Hs), W); lr = legs(mr, int(rtop + f * Hr), mr.shape[1])
    if len(lb) == 2 and len(lr) == 2:
        wb = np.mean([g[1] - g[0] for g in lb]) / Hs; wr = np.mean([g[1] - g[0] for g in lr]) / Hr
        ratio.append(min(1.0, max(0.8, wr / wb)))
    else: ratio.append(1.0)
ratio = np.convolve(np.pad(np.array(ratio), 12, mode='edge'), np.ones(25) / 25, 'valid')
ramp = np.clip((fs - f0) / 0.03, 0, 1) * np.clip((f1 - fs) / 0.03, 0, 1)
sc = 1 - (1 - ratio) * ramp
print('scale min %.3f mean %.3f' % (sc.min(), sc.mean()))
# per-row leg centres and half widths, smoothed
rows = np.arange(int(top + f0 * Hs), int(top + f1 * Hs))
C = np.full((len(rows), 2), np.nan); HW = np.full((len(rows), 2), np.nan)
for i, y in enumerate(rows):
    lb = legs(m, y, W)
    if len(lb) == 2:
        for j in range(2): C[i, j] = (lb[j][0] + lb[j][1]) / 2; HW[i, j] = (lb[j][1] - lb[j][0]) / 2
for j in range(2):
    ok = ~np.isnan(C[:, j]); C[:, j] = np.interp(np.arange(len(rows)), np.where(ok)[0], C[ok, j]); HW[:, j] = np.interp(np.arange(len(rows)), np.where(ok)[0], HW[ok, j])
    C[:, j] = cv2.GaussianBlur(C[:, j].reshape(-1, 1), (1, 0), 6).ravel(); HW[:, j] = cv2.GaussianBlur(HW[:, j].reshape(-1, 1), (1, 0), 6).ravel()
mapx = np.tile(np.arange(W, dtype=np.float32), (H, 1)); mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
X = np.arange(W, dtype=np.float32)
for i, y in enumerate(rows):
    s = np.interp((y - top) / Hs, fs, sc)
    if s > 0.999: continue
    dx = np.zeros(W, np.float32)
    for j in range(2):
        c, hw = C[i, j], HW[i, j]; w = hw * 1.7
        t = np.abs(X - c)
        taper = np.clip((w - t) / (w - hw), 0, 1) ** 1.0
        taper[t <= hw] = 1.0
        dx += (X - c) * (1 / s - 1) * taper
    mapx[y] = X + dx
out = cv2.remap(a, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
