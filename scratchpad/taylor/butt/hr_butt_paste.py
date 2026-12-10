"""Her-right butt: paste an edit sample behind the hand, then warp the back contour onto the mirrored her-left one.
python hr_butt_paste.py HR11b.png sample.png HL11bmir.png out.png"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw
hp, sp, tp, op = sys.argv[1:5]
HR = np.asarray(Image.open(hp).convert('RGB')).astype(np.float32)
S = np.asarray(Image.open(sp).convert('RGB').resize((HR.shape[1], HR.shape[0]), Image.LANCZOS)).astype(np.float32)
TG = np.asarray(Image.open(tp).convert('RGB')).astype(np.float32)
H, W = HR.shape[:2]
bgc = np.median(HR[5:40, 5:40].reshape(-1, 3), 0)
g = lambda x: 0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2]

best = (1e18, 0, 0)
rows = np.r_[600:950, 1450:2200]
gH = g(HR)
for dy in np.arange(-4, 4.01, 0.25):
    for dx in np.arange(-4, 4.01, 0.25):
        w = cv2.warpAffine(g(S), np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        e = float(np.mean((w[rows, 450:1150] - gH[rows, 450:1150]) ** 2))
        if e < best[0]:
            best = (e, dx, dy)
print('register dx %.2f dy %.2f rmse %.1f' % (best[1], best[2], best[0] ** 0.5))
S = cv2.warpAffine(S, np.float32([[1, 0, best[1]], [0, 1, best[2]]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# region behind the forearm / glove / fingers (HR faces right: the back is on the left)
R_POLY = [(738, 990), (740, 1060), (737, 1100), (736, 1200), (735, 1250), (733, 1285), (745, 1300), (790, 1312),
          (820, 1330), (840, 1345), (840, 1400), (430, 1400), (430, 990)]
rm = Image.new('L', (W, H), 0); ImageDraw.Draw(rm).polygon(R_POLY, fill=255)
reg = np.asarray(rm) > 0
a = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 1.0)
a[1340:1400] *= np.linspace(1, 0, 60)[:, None]
a[990:1002] *= np.linspace(0, 1, 12)[:, None]
out = HR * (1 - a[..., None]) + S * a[..., None]


def frame(img):
    m = np.abs(img - bgc).sum(2) > 45
    r = m.sum(1); t = int(np.where(r > 150)[0][0]); s = int(np.where(r > 0)[0][-1]); h = s - t
    heel = np.mean([np.where(m[int(t + f * h)])[0].min() for f in np.arange(0.975, 0.99, 0.003)])
    return m, t, h, heel


mO, tO, hO, heO = frame(out)
mT, tT, hT, heT = frame(TG)
ys = np.arange(int(tO + 0.395 * hO), int(tO + 0.605 * hO))
cur, tgt = [], []
for y in ys:
    fy = (y - tO) / hO
    cur.append(np.where(mO[y])[0].min())
    yt = int(round(tT + fy * hT))
    tgt.append(heO + (np.where(mT[yt])[0].min() - heT) * hO / hT)
cur, tgt = np.array(cur, float), np.array(tgt, float)
d = tgt - cur
k = np.exp(-0.5 * (np.arange(-12, 13) / 4) ** 2); k /= k.sum()
d = np.convolve(np.pad(d, 12, mode='edge'), k, 'valid')
fys = (ys - tO) / hO
d *= np.clip((fys - 0.40) / 0.02, 0, 1) * np.clip((0.60 - fys) / 0.02, 0, 1)
print('contour shift px: min %.1f max %.1f' % (d.min(), d.max()))
mapx = np.tile(np.arange(W, dtype=np.float32), (H, 1))
mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
xs = np.arange(W, dtype=np.float32)
L = 55.0
for y, xc, dd in zip(ys, cur, d):
    s = np.clip(1 - (xs - xc) / L, 0, 1); s = s * s * (3 - 2 * s)
    mapx[y] = np.interp(xs, xs + dd * s, xs)
warped = cv2.remap(out, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
keep = ~reg
warped[keep] = out[keep]
Image.fromarray(np.clip(warped, 0, 255).astype(np.uint8)).save(op)
