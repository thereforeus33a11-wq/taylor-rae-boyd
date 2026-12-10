"""Her-left butt: paste sample 0 behind the arm/hand, then warp its back contour to the mirrored her-right one.
python hl_butt_fix.py HL10c.png sample.png HRmir.png out.png [dbg_prefix]"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw
hp, sp, rp, op = sys.argv[1:5]
dbg = sys.argv[5] if len(sys.argv) > 5 else None
HL = np.asarray(Image.open(hp).convert('RGB')).astype(np.float32)
S0 = np.asarray(Image.open(sp).convert('RGB').resize((HL.shape[1], HL.shape[0]), Image.LANCZOS)).astype(np.float32)
RM = np.asarray(Image.open(rp).convert('RGB')).astype(np.float32)
H, W = HL.shape[:2]
bgc = np.median(HL[5:40, 5:40].reshape(-1, 3), 0)
g = lambda x: 0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2]

# 1) register sample to HL on the legs and upper body (rows outside the edited band)
best = (1e18, 0, 0)
rows = np.r_[600:950, 1450:2200]
for dy in np.arange(-3, 3.01, 0.25):
    for dx in np.arange(-3, 3.01, 0.25):
        A = np.float32([[1, 0, dx], [0, 1, dy]])
        w = cv2.warpAffine(g(S0), A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        e = float(np.mean((w[rows, 500:1200] - g(HL)[rows, 500:1200]) ** 2))
        if e < best[0]:
            best = (e, dx, dy)
print('register dx %.2f dy %.2f rmse %.1f' % (best[1], best[2], best[0] ** 0.5))
S0 = cv2.warpAffine(S0, np.float32([[1, 0, best[1]], [0, 1, best[2]]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# 2) region behind the arm/hand
R_POLY = [(941, 985), (939, 1000), (938, 1055), (947, 1060), (951, 1100), (953, 1150), (955, 1200), (951, 1235),
          (947, 1262), (941, 1280), (931, 1302), (900, 1310), (870, 1318), (850, 1340), (850, 1400), (1150, 1400),
          (1150, 985)]
rm = Image.new('L', (W, H), 0); ImageDraw.Draw(rm).polygon(R_POLY, fill=255)
reg = np.asarray(rm) > 0
a = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 1.0)
a[1340:1400] *= np.linspace(1, 0, 60)[:, None]          # fade into the thigh below the crease
out = HL * (1 - a[..., None]) + S0 * a[..., None]

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(op); sys.exit(0)
# 3) warp the back contour (x as a function of fy) to the mirrored her-right contour
def frame(img):
    m = np.abs(img - bgc).sum(2) > 45
    r = m.sum(1); t = int(np.where(r > 150)[0][0]); s = int(np.where(r > 0)[0][-1])
    fx = np.mean([np.where(m[int(t + f * (s - t))])[0].min() for f in np.arange(0.56, 0.60, 0.005)])
    return m, t, s, fx
mH, tH, sH, fxH = frame(HL)
mO, tO, sO, fxO = frame(out)
mR, tR, sR, fxR = frame(RM)
hH, hR = sH - tH, sR - tR
ys = np.arange(int(tH + 0.355 * hH), int(tH + 0.575 * hH))
cur, tgt = [], []
for y in ys:
    fy = (y - tH) / hH
    xo = np.where(mO[y])[0].max()
    yr = int(round(tR + fy * hR))
    xr = np.where(mR[yr])[0].max()
    xt = fxH + (xr - fxR) * hH / hR
    cur.append(xo); tgt.append(xt)
cur, tgt = np.array(cur, float), np.array(tgt, float)
d = tgt - cur
d = np.convolve(np.pad(d, 6, mode='edge'), np.ones(13) / 13, 'valid')
fys = (ys - tH) / hH
# keep the waist and the thigh as they are: ramp the correction in and out
ramp = np.clip((fys - 0.365) / 0.02, 0, 1) * np.clip((0.565 - fys) / 0.02, 0, 1)
d *= ramp
print('contour shift px: min %.1f max %.1f' % (d.min(), d.max()))
mapx = np.tile(np.arange(W, dtype=np.float32), (H, 1))
mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
for y, xc, dd in zip(ys, cur, d):
    x_a = xc - 130                                       # anchor inside the body (behind the hand edge)
    xs = np.arange(W, dtype=np.float32)
    # forward map: x -> x + dd * ramp(x); inverse approximated for small dd
    t = np.clip((xs - x_a) / (xc - x_a), 0, 1)
    fwd = xs + dd * t
    mapx[y] = np.interp(xs, fwd, xs)
warped = cv2.remap(out, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# never move the arm/hand: keep pixels left of the region boundary from the un-warped composite
keep = ~reg
warped[keep] = out[keep]
Image.fromarray(np.clip(warped, 0, 255).astype(np.uint8)).save(op)
if dbg:
    np.save(dbg + '_d.npy', np.stack([ys, cur, tgt, d]))
