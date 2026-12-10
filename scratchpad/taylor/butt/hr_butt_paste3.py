"""Her-right butt: paste an edit sample behind the hand, then warp the back contour onto the mirrored her-left one.
python hr_butt_paste.py HR11b.png sample.png HL11bmir.png out.png"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw
hp, sp, tp, op = sys.argv[1:5]
Y0 = int(sys.argv[5]) if len(sys.argv) > 5 else 990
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


def frame(img):
    m = np.abs(img - bgc).sum(2) > 45
    r = m.sum(1); t = int(np.where(r > 150)[0][0]); s = int(np.where(r > 0)[0][-1]); h = s - t
    heel = np.mean([np.where(m[int(t + f * h)])[0].min() for f in np.arange(0.975, 0.99, 0.003)])
    return m, t, h, heel


mT, tT, hT, heT = frame(TG)
_, tO, hO, heO = frame(HR)


def to_target(img):
    m = np.abs(img - bgc).sum(2) > 45
    ys = np.arange(int(tO + 0.395 * hO), int(tO + 0.635 * hO))
    cur, tgt = [], []
    for y in ys:
        fy = (y - tO) / hO
        cur.append(np.where(m[y])[0].min())
        yt = int(round(tT + fy * hT))
        tgt.append(heO + (np.where(mT[yt])[0].min() - heT) * hO / hT)
    cur, tgt = np.array(cur, float), np.array(tgt, float)
    d = tgt - cur
    k = np.exp(-0.5 * (np.arange(-12, 13) / 4) ** 2); k /= k.sum()
    d = np.convolve(np.pad(d, 12, mode='edge'), k, 'valid')
    fys = (ys - tO) / hO
    d *= np.clip((fys - 0.40) / 0.02, 0, 1) * np.clip((0.63 - fys) / 0.02, 0, 1)
    print('contour shift px: min %.1f max %.1f' % (d.min(), d.max()))
    mapx = np.tile(np.arange(W, dtype=np.float32), (H, 1))
    mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
    xs = np.arange(W, dtype=np.float32)
    L = 55.0
    for y, xc, dd in zip(ys, cur, d):
        s = np.clip(1 - (xs - xc) / L, 0, 1); s = s * s * (3 - 2 * s)
        mapx[y] = np.interp(xs, xs + dd * s, xs)
    return cv2.remap(img, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


HRw, Sw = to_target(HR), to_target(S)
# region: from the back up to the middle of the hand / forearm outline (the same line in both images)
gH = g(HR)
bx = {}
for y in range(Y0, 1300):
    lo = 740 if y < 1075 else (715 if y < 1120 else 700)
    r = np.where(gH[y, lo:800] < 80)[0]
    if len(r):
        bx[y] = lo + r[0]
yy = np.array(sorted(bx)); xx = np.array([bx[y] for y in yy], float)
med = np.array([np.median(xx[max(0, i - 7):i + 8]) for i in range(len(xx))])
ok = np.abs(xx - med) < 4
edge = np.interp(np.arange(Y0, 1300), yy[ok], xx[ok]) + 1.5
pts = [(edge[i], Y0 + i) for i in range(0, 1300 - Y0, 2)] + [(790, 1312), (820, 1330), (840, 1345), (840, 1420), (430, 1420), (430, Y0)]
rm = Image.new('L', (W, H), 0); ImageDraw.Draw(rm).polygon(pts, fill=255)
reg = np.asarray(rm) > 0
a = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 0.8)
a[1360:1420] *= np.linspace(1, 0, 60)[:, None]
a[Y0:Y0 + 16] *= np.linspace(0, 1, 16)[:, None]
out = HRw * (1 - a[..., None]) + Sw * a[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(op)
