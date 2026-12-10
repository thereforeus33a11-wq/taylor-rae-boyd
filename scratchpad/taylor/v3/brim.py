"""Shorten a profile visor brim by squeezing the visor pixels horizontally toward the head.
python brim.py src dst xa xb ya yb anchor_x scale"""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
xa, xb, ya, yb, ax = map(int, sys.argv[3:8]); s = float(sys.argv[8])
t0, t1 = (int(sys.argv[9]), int(sys.argv[10])) if len(sys.argv) > 10 else (ya, ya)
kslope = float(sys.argv[11]) if len(sys.argv) > 11 else 0.0   # strand slant: x shift per row going up  # rows above t0 stay put, full squeeze below t1
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
box = im[ya:yb, xa:xb]
R, G, B = box[..., 0], box[..., 1], box[..., 2]
sat = box.max(2) - box.min(2)
red = (R > 85) & (G < 85) & (R > G + 45) & (R > B + 10)
pink = (R > 150) & (R > G + 40) & (B >= G - 8)          # the brim's pink highlight; skin has B well below G
red = red | pink
dark = box.max(2) < 95
M = red | (dark & cv2.dilate(red.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool))
M = cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(M)
M = lab == (1 + np.argmax(st[1:, 4]))
# outline halo: greyish pixels hugging the visor
blonde0 = (R > 200) & (G > 170) & (B > 120) & (sat > 25)
near_blonde = cv2.dilate(blonde0.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
M = M | (cv2.dilate(M.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & (sat < 30) & ((box.mean(2) > 125) | ~near_blonde))
H, W = M.shape
yy, xx = np.mgrid[0:H, 0:W]
Y = yy + ya; X = xx + xa
w = np.clip((Y - t0) / max(1, t1 - t0), 0, 1); w = w * w * (3 - 2 * w)
sy = 1 - (1 - s) * w
src_x = ax + (X - ax) / sy - xa
ok = (src_x >= 0) & (src_x <= W - 1)
j0 = np.clip(np.floor(src_x).astype(int), 0, W - 1); j1 = np.clip(j0 + 1, 0, W - 1); f = (src_x - j0)[..., None]
Ms = M[yy, j0] & np.where(f[..., 0] > 0.01, M[yy, j1], True) & ok
col = box[yy, j0] * (1 - f) + box[yy, j1] * f
new = box.copy(); new[Ms] = col[Ms]; newM = Ms
side = slice(xa - 40, xa - 8) if ax > xa else slice(xb + 8, xb + 40)
bgrow = np.median(im[ya:yb, side], 1)                     # per-row background (it has a slight gradient)
bgc = np.median(bgrow, 0)
isbg = (np.abs(box - bgc).max(2) < 10) & (sat < 12)
fig = (sat > 25) & (box.mean(2) > 120)                    # hair or skin, not outline fringe or background
vac = M & ~newM
for j in range(W):
    for r in np.where(vac[:, j])[0]:
        hit = None
        for k in range(r, min(H, r + 32)):
            if fig[k, j] and not M[k, j]: hit = k; break
            if isbg[k, j] and not M[k, j]: break
        if hit is None:
            new[r, j] = bgrow[r]
        else:
            jj = int(round(j - kslope * (hit - r)))   # follow the strand's slant back down to its source pixel
            jj = min(max(jj, 0), W - 1)
            k2 = hit
            while k2 < min(H, hit + 6) and (M[k2, jj] or not fig[k2, jj]) and not isbg[k2, jj]: k2 += 1
            new[r, j] = box[k2, jj] if (k2 < H and not M[k2, jj]) else box[hit, j]
# leftover fringe of the old outline: greyish/dark specks in the old brim zone, away from the new brim and from hair
Z = cv2.dilate(M.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
nsat = new.max(2) - new.min(2)
nfig = (nsat > 25) & (new.mean(2) > 120)
keep_near = cv2.dilate((newM | nfig).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
junk = Z & ~keep_near & (nsat < 35) & (np.abs(new - bgrow[:, None, :]).max(2) > 6)
new[junk] = np.broadcast_to(bgrow[:, None, :], new.shape)[junk]
out = im.copy(); out[ya:yb, xa:xb] = new
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
z = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((xa - 40, ya - 60, xb + 40, yb + 160))
z.resize((z.width * 2, z.height * 2), Image.LANCZOS).save(dst.replace(".png", "_brim.png"))
