"""Make the two side views mirror-consistent from waist to ankle.
python side_match.py HL.png HR.png outHL.png outHR.png [w_hl]
Front and back body contours are measured per normalised height fy (top..sole), relative to the back of the
ground heel. Target = weighted average (w_hl for her-left, 1-w_hl for mirrored her-right). Each view is warped
horizontally so its contours land on the target; only a 60 px band inside each contour (and the background
outside it) moves, with the correction ramped in from fy 0.40-0.42 and out at 0.88-0.91."""
import sys
import numpy as np, cv2
from PIL import Image
hlp, hrp, ohl, ohr = sys.argv[1:5]
w_hl = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
L = 60.0


def load(p, mirror):
    im = Image.open(p).convert('RGB')
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(im).astype(np.float32)
    bg = np.median(a[5:40, 5:40].reshape(-1, 3), 0)
    m = np.abs(a - bg).sum(2) > 45
    r = m.sum(1); t = int(np.where(r > 150)[0][0]); s = int(np.where(r > 0)[0][-1]); h = s - t
    heel = np.mean([np.where(m[int(t + f * h)])[0].max() for f in np.arange(0.975, 0.99, 0.003)])
    return a, m, t, h, heel


# both in "faces left" orientation: her-left as is, her-right mirrored. back = max x, front = min x
A = [load(hlp, False), load(hrp, True)]
FY = np.arange(0.395, 0.915, 0.001)


def contours(a, m, t, h, heel):
    fr, bk = [], []
    for fy in FY:
        y = int(round(t + fy * h)); xs = np.where(m[y])[0]
        fr.append((xs.min() - heel) / h); bk.append((xs.max() - heel) / h)
    return np.array(fr), np.array(bk)


C = [contours(*v) for v in A]
tf = w_hl * C[0][0] + (1 - w_hl) * C[1][0]
tb = w_hl * C[0][1] + (1 - w_hl) * C[1][1]
ramp = np.clip((FY - 0.40) / 0.02, 0, 1) * np.clip((0.91 - FY) / 0.03, 0, 1)


def smooth(v, s=8):
    k = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, 3 * s, mode='edge'), k, 'valid')


outs = []
for (a, m, t, h, heel), (fr, bk) in zip(A, C):
    H, W = m.shape
    df = smooth((tf - fr) * h) * ramp
    db = smooth((tb - bk) * h) * ramp
    print('front shift px %.1f..%.1f  back shift px %.1f..%.1f' % (df.min(), df.max(), db.min(), db.max()))
    mapx = np.tile(np.arange(W, dtype=np.float32), (H, 1))
    mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
    xs = np.arange(W, dtype=np.float32)
    rows = np.round(t + FY * h).astype(int)
    for y in range(rows.min(), rows.max() + 1):
        i = np.argmin(np.abs(rows - y))
        if ramp[i] == 0:
            continue
        xf = heel + fr[i] * h; xb = heel + bk[i] * h
        sf = np.clip(1 - (xs - xf) / L, 0, 1); sf = sf * sf * (3 - 2 * sf)     # 1 outside front, fades inward
        sb = np.clip(1 - (xb - xs) / L, 0, 1); sb = sb * sb * (3 - 2 * sb)
        fwd = xs + df[i] * sf + db[i] * sb
        mapx[y] = np.interp(xs, fwd, xs)
    w = cv2.remap(a, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    outs.append(w)
Image.fromarray(np.clip(outs[0], 0, 255).astype(np.uint8)).save(ohl)
Image.fromarray(np.clip(outs[1], 0, 255).astype(np.uint8)).transpose(Image.FLIP_LEFT_RIGHT).save(ohr)
