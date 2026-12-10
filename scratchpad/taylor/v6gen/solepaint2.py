"""Paint Taylor's untanned soles as a crisp cel band along the bottom contour of each foot.

python solepaint2.py src dst cfg.json [overlay.png]

cfg.json is a list of feet:
  {"box":[x0,y0,x1,y1],               area that holds this foot
   "ymin":[[x,y],...],                bottom-contour pixels must lie at or below this line (keeps strap tops out)
   "hb":[[x,h],...],                  band thickness (px) above the bottom contour, along x
   "heel":{"side":"R"|"L","x":[xa,xb],"y":[ytop,ybot],"w":w,"taper":t}   optional wrap up the heel back
   "soft":2.0}                        width of the antialiased edge
Model (from the originals, e0ecdde0 pedal foot): the sole is a separate pale cel tone with no ink line,
lit (238,195,167), shaded down to about (212,170,140); the band follows the bottom outline at a steady
~10-12% of the foot's height, a thin rim under the toes, and wraps up the heel back to the rear bulge.
"""
import json, sys
import cv2, numpy as np
from PIL import Image

src, dst, cfgp = sys.argv[1:4]
ovp = sys.argv[4] if len(sys.argv) > 4 else None
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr = G / np.maximum(R, 1)
skin = (R - B > 30) & (R > 110) & (Y > 85) & (gr < 0.86)
plum = (R > G + 15) & (B > G) & (Y < 110)          # flip-flop footbed / strap
ink = Y < 70
LIT, DARK = np.array([238, 195, 167], np.float32), np.array([212, 170, 140], np.float32)
Y_LIT, Y_SH = 0.3 * 225 + 0.59 * 157 + 0.11 * 132, 0.3 * 182 + 0.59 * 114 + 0.11 * 90
H, W = Y.shape
cov_all = np.zeros((H, W), np.float32)


def interp(pts, x):
    p = np.array(pts, float)
    return np.interp(x, p[:, 0], p[:, 1])


for f in json.load(open(cfgp)):
    x0, y0, x1, y1 = f['box']
    sk = skin[y0:y1, x0:x1]
    h, w = sk.shape
    xs = np.arange(x0, x1)
    soft = f.get('soft', 2.0)
    # bottom contour per column: the lowest skin pixel whose next non-skin pixels below reach the plum footbed
    ymin = interp(f['ymin'], xs)
    yb = np.full(w, np.nan)
    for j in range(w):
        for i in range(h - 2, -1, -1):
            if not sk[i, j] or sk[i + 1, j] or y0 + i < ymin[j]:
                continue
            below = slice(y0 + i + 1, min(H, y0 + i + 8))
            col_plum = plum[below, x0 + j]
            if col_plum.any() and not skin[below, x0 + j][:np.argmax(col_plum)].any():
                yb[j] = i
                break
    # smooth the contour so the band's top edge runs parallel to the sole, not to every pixel step
    ok = ~np.isnan(yb)
    med = yb.copy()
    for j in np.nonzero(ok)[0]:
        win = yb[max(0, j - 2):j + 3]; med[j] = np.nanmedian(win)
    sm = interp(f.get('sm', [[x0, 9], [x1, 9]]), xs)
    ys = np.full(w, np.nan)
    for j in np.nonzero(ok)[0]:
        r = int(sm[j] // 2)
        win = med[max(0, j - r):j + r + 1]
        ys[j] = np.nanmean(win)
    thr_b = interp(f['hb'], xs)
    cov = np.zeros((h, w), np.float32)
    ii = np.arange(h)[:, None]
    for j in np.nonzero(ok)[0]:
        dist = ys[j] - ii[:, 0]
        c = np.clip((thr_b[j] - dist) / soft + 0.5, 0, 1)
        c[ii[:, 0] > yb[j] + 1] = 0
        cov[:, j] = c
    hl = f.get('heel')
    if hl:
        hb_ = np.zeros_like(sk)
        xa, xb = hl['x']; yt, yb = hl['y']
        step = 1 if hl['side'] == 'R' else -1
        for i in range(max(0, yt - y0), min(h, yb - y0 + 1)):
            for j in range(max(0, xa - x0), min(w, xb - x0 + 1)):
                if not sk[i, j]:
                    continue
                nb = [x0 + j + step * k for k in (1, 2, 3, 4)]
                if any(0 <= q < W and not skin[y0 + i, q] for q in nb):
                    hb_[i, j] = True
        if hb_.any():
            d, lab = cv2.distanceTransformWithLabels((~hb_).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            bi, bj = np.nonzero(hb_)
            order = np.argsort(bi * w + bj)
            li = np.zeros(lab.max() + 1, int)
            li[1:len(order) + 1] = bi[order]
            yy = y0 + li[lab]
            t = hl['w'] * np.clip((yy - yt) / hl.get('taper', 12), 0, 1)
            cov = np.maximum(cov, np.clip((t - d) / soft + 0.5, 0, 1))
    cov *= sk
    cov_all[y0:y1, x0:x1] = np.maximum(cov_all[y0:y1, x0:x1], cov)

# local tan from the skin outside the band (normalized convolution)
band = cov_all > 0.02
base = skin & ~band
wgt = cv2.GaussianBlur(base.astype(np.float32), (0, 0), 9)
tan = np.stack([cv2.GaussianBlur(a[..., c] * base, (0, 0), 9) for c in range(3)], -1) / np.maximum(wgt[..., None], 1e-3)
Yt = 0.3 * tan[..., 0] + 0.59 * tan[..., 1] + 0.11 * tan[..., 2]
s = np.clip((Yt - Y_SH) / (Y_LIT - Y_SH), 0, 1)[..., None]
sole = DARK + (LIT - DARK) * s
# keep a quarter of the original light/dark variation so the form still reads
rel = np.clip((Y - Yt) / np.maximum(Yt, 1), -0.25, 0.15)[..., None]
sole = sole * (1 + 0.12 * rel)
c = cov_all[..., None]
out = out * (1 - c) + sole * c
# antialiased pixels on the outline next to the band: lift them by the same ratio
ring = cv2.dilate(band.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~skin & ~ink & (Y > 60)
ratio = np.clip(sole / np.maximum(tan, 1), 1, 1.4)
w_ring = np.clip((Y - 60) / 110, 0, 1)[..., None] * 0.7
out[ring] = (a * (1 + (ratio - 1) * w_ring))[ring]
print('band px', int(band.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
if ovp:
    o = a.copy().astype(np.uint8)
    o[band] = (0.4 * o[band] + 0.6 * np.array([0, 255, 0])).astype(np.uint8)
    Image.fromarray(o).save(ovp)
