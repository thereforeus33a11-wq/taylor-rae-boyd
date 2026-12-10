"""Repaint the end of a pale band cleanly.

python band_end.py src dst cfg.json
cfg = {"ends": [{
  "region": [[x,y],...],                  pixels that may change
  "top": [[x,y],...],                     band top edge (band is below it), 4x antialiased
  "mode": "map" | "split",
  # map:   every skin pixel below the top edge is unmixed from ink (luminance vs the local clean tan) and
  #        its tan colour is mapped to pale per channel (tan shade (188,116,90)->(210,168,136), lit
  #        (228,162,138)->(243,204,172)), then the ink is laid back.
  # split: flat cel colours: tan/pale shade on one side of "split" line, tan/pale lit on the other.
  "split": [[x,y],[x,y]], "tan": [[r,g,b] shade, [r,g,b] lit], "pale": [[shade],[lit]]
}]}"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw

src, dst, cfgp = sys.argv[1:4]
cfg = json.load(open(cfgp))
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
SS = 4
INK = np.array([16, 8, 6], np.float32)
K = np.array([33 / 40, 36 / 46, 36 / 48], np.float32)
C = np.array([210, 168, 136], np.float32) - K * np.array([188, 116, 90], np.float32)


def lum(x):
    return 0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2]


def cov_poly(pts):
    im = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(im).polygon([(p[0] * SS, p[1] * SS) for p in pts], fill=255)
    return np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32) / 255


out = a.copy()
for e in cfg['ends']:
    reg = cov_poly(e['region']) > 0.5
    top = [tuple(p) for p in e['top']]
    # edge coordinates: pixel (x,y) spans [x,x+1)x[y,y+1); curve points are given in pixel-centre coords
    tp = [(x + 0.5, y + 0.5) for x, y in top]
    cb = cov_poly(tp + [(tp[-1][0], H), (tp[0][0], H)])
    if e.get('bottom'):
        bp = [(x + 0.5, y + 0.5) for x, y in e['bottom']]
        cb = np.clip(cb - cov_poly(bp + [(bp[-1][0], H), (bp[0][0], H)]), 0, 1)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = lum(a)
    skin = (R - B > 15) & (R > 40) & ~((R > 120) & (G / np.maximum(R, 1) < 0.5))
    if e['mode'] == 'split':
        (sx0, sy0), (sx1, sy1) = e['split']
        # lit side = to the right of the line (larger x)
        far = 4000
        d = np.array([sx1 - sx0, sy1 - sy0], float); d /= np.hypot(*d)
        p0 = np.array([sx0, sy0]) - d * far + 0.5; p1 = np.array([sx1, sy1]) + d * far + 0.5
        nrm = np.array([d[1], -d[0]])
        if nrm[0] < 0:
            nrm = -nrm
        cl = cov_poly([tuple(p0), tuple(p1), tuple(p1 + nrm * far), tuple(p0 + nrm * far)])
        ts, tl = [np.array(c, np.float32) for c in e['tan']]
        ps, pl = [np.array(c, np.float32) for c in e['pale']]
        tan = ts * (1 - cl[..., None]) + tl * cl[..., None]
        pal = ps * (1 - cl[..., None]) + pl * cl[..., None]
        col = tan * (1 - cb[..., None]) + pal * cb[..., None]
        m = reg & skin & (Y > 120)
        out[m] = col[m]
        print('split painted', int(m.sum()))
    else:
        clean = skin & (Y > 120) & (G / np.maximum(R, 1) < 0.735) & ~reg | (reg & skin & (Y > 130) & (G / np.maximum(R, 1) < 0.735))
        cm = clean.astype(np.float32)
        loc = np.zeros_like(a); done = np.zeros((H, W), bool)
        for s in (2, 4, 8, 16):
            w = cv2.GaussianBlur(cm, (0, 0), s)
            num = np.stack([cv2.GaussianBlur(a[..., c] * cm, (0, 0), s) for c in range(3)], -1)
            ok = ~done & (w > 0.1)
            loc[ok] = (num / np.maximum(w[..., None], 1e-4))[ok]; done |= ok
        tanlike = G / np.maximum(R, 1) < 0.755
        m = reg & skin & tanlike & (cb > 0)
        al = np.clip((lum(loc) - Y) / np.maximum(lum(loc) - 12, 1), 0, 1)
        al[Y > lum(loc) - 8] = 0
        nearink = cv2.dilate((Y < 60).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
        al[~nearink] = 0
        un = (a - INK * al[..., None]) / np.maximum(1 - al[..., None], 0.05)
        un = np.where(al[..., None] > 0.85, loc, un)
        mp = np.clip(un * K + C, 0, 255)
        new = INK * al[..., None] + mp * (1 - al[..., None])
        new = a * (1 - cb[..., None]) + new * cb[..., None]
        out[m] = new[m]
        print('mapped', int(m.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
