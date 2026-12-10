"""Step 7: landmarks for straight.py on a final image.

Start from straight.py's own automatic points (irises, eye corners, mouth,
nose, neck, notch: these it finds well, and its overlay is checked by eye).
Then replace what the hair hides or the auto pass gets wrong:
  - eye_L.in: under the hair lock. Estimate = the exact pixel mirror of the
    measured eye_R.in (the L eye is the pixel mirror of the R eye).
  - face_R: measured on the image: the skin-side 50 % luma crossing of the
    outline ink, scanning out from the face, every 2 rows, y 286-404.
  - face_L: v14's hand-checked outline (unchanged on the image-left), with
    the part under the lock (rows 337-359) and the chin from the drawn curve
    (scripts/s2_jaw.outline_L), checked against the image where visible.
  - chin: lowest point of the measured outline (centre of the flat bottom).
  - brows: the ends of the brow ink, measured on the image.
Usage: python s7_landmarks.py <final.png> <auto.json> <out.json>
"""
import json
import sys
import numpy as np
from scipy import ndimage as ndi
from common import *
from s2_jaw import outline_L


def scan_edge(Y, y, x_start, step, x_stop):
    """Skin-side 50 % crossing of the first ink run met going from x_start."""
    xs = np.arange(x_start, x_stop, step)
    row = Y[y]
    skin = np.median(row[xs[:6]])
    for i, x in enumerate(xs[1:], 1):
        if row[x] < 60:                      # inside the ink
            ink = row[x]
            thr = (skin + ink) / 2.0
            # walk back to the crossing
            for j in range(i, 0, -1):
                a, b = row[xs[j - 1]], row[xs[j]]
                if a >= thr > b:
                    t = (a - thr) / max(a - b, 1e-6)
                    return float(xs[j - 1] + t * step)
            return float(x)
    return None


def scan_edge_vertical(Y, x, y_start, y_stop):
    col = Y[:, x]
    ys = np.arange(y_start, y_stop)
    skin = np.median(col[ys[:5]])
    for i, y in enumerate(ys[1:], 1):
        if col[y] < 60:
            thr = (skin + col[y]) / 2.0
            for j in range(i, 0, -1):
                a, b = col[ys[j - 1]], col[ys[j]]
                if a >= thr > b:
                    return float(ys[j - 1] + (a - thr) / max(a - b, 1e-6))
            return float(y)
    return None


def brow_ends(img, box):
    x0, y0, x1, y1 = box
    Y = luma(img[y0:y1, x0:x1])
    ink = Y < 70
    ink = ndi.binary_opening(ink, structure=np.ones((1, 5)))     # the brow body
    lab, n = ndi.label(ink)
    if n == 0:
        return None
    sz = ndi.sum(ink, lab, index=np.arange(1, n + 1))
    m = lab == (1 + int(np.argmax(sz)))
    ys, xs = np.nonzero(m)
    l, r = xs.min(), xs.max()
    return ([float(l + x0), float(ys[xs == l].mean() + y0)], [float(r + x0), float(ys[xs == r].mean() + y0)])


def main(img_p, auto_p, out_p):
    a = load(img_p)
    Y = luma(a)
    auto = json.load(open(auto_p))['landmarks']
    lm = {'image': img_p, 'axis_x': 800.0}
    for k in ('iris_L', 'iris_R', 'mouth', 'nose', 'neck_L', 'neck_R', 'notch'):
        lm[k] = auto[k]
    for k in ('iris_L', 'iris_R'):
        lm[k] = {kk: lm[k][kk] for kk in ('c', 'w', 'h')}
    eR = dict(auto['eye_R'])
    eL = dict(auto['eye_L'])
    eL['in'] = [1599.0 - eR['in'][0], eR['in'][1]]
    lm['eye_R'], lm['eye_L'] = eR, eL
    # face R: measured
    fR = []
    for y in range(286, 405, 2):          # below the eye's lower liner
        xs0 = 826 if y < 366 else 801
        x = scan_edge(Y, y, xs0, 1, 930)
        if x is not None:
            fR.append([round(x, 2), float(y)])
    # chin: the bottom of the outline, by columns
    bot = []
    for x in range(786, 815):
        yv = scan_edge_vertical(Y, x, 392, 430)
        if yv is not None:
            bot.append((x, yv))
    bot = np.array(bot)
    ymax = bot[:, 1].max()
    flat = bot[bot[:, 1] >= ymax - 0.35]
    chin = [float(flat[:, 0].mean()), float(ymax)]
    fR.append([chin[0], chin[1]])
    # face L: drawn outline (v14 hand points + hidden part + chin), checked
    cl = np.array(outline_L())
    fL = []
    chk = []
    for y in range(286, 405, 2):
        x = float(np.interp(y, cl[:, 1], cl[:, 0]))
        fL.append([round(x, 2), float(y)])
        if not (336 <= y <= 360):
            xm = scan_edge(Y, y, int(x) + 6, -1, int(x) - 14)
            if xm is not None:
                chk.append(round(xm - x, 2))
    fL.append([chin[0], chin[1]])
    lm['face_L'], lm['face_R'], lm['chin'] = fL, fR, chin
    bR = brow_ends(a, (812, 222, 900, 244))
    bL = brow_ends(a, (700, 222, 790, 244))
    if bR:
        lm['brow_R'] = {'in': bR[0], 'out': bR[1]}
    if bL:
        lm['brow_L'] = {'out': bL[0], 'in': bL[1]}
    lm['occluded'] = ['eye_L.in (under the lock; pixel mirror of eye_R.in)',
                      'face_L rows 337-359 (under the lock; drawn curve)',
                      'brow_L.in (end under the central bang)']
    lm['notes'] = ('A/scripts/s7_landmarks.py. face_L check vs image where visible: median %.2f px, max |%.2f| px.'
                   % (float(np.median(chk)) if chk else 0, float(np.max(np.abs(chk))) if chk else 0))
    json.dump(lm, open(out_p, 'w'), indent=1)
    print(lm['notes'])
    print('chin', [round(c, 2) for c in chin], 'brow_L', lm.get('brow_L'), 'brow_R', lm.get('brow_R'))


if __name__ == '__main__':
    main(*sys.argv[1:4])
