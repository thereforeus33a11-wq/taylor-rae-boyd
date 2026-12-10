#!/usr/bin/env python3
"""regiongap.py - per-region quality measures of a front head, each image measured on its OWN region map.

Usage:
  python regiongap.py --img IMG --labels IMG_labels.png [--freckles IMG_freckles.json] [--blush IMG_blush.png]
                      [--json out.json] [--name NAME]
  python regiongap.py --table A.json B.json ...        (prints a side-by-side table)

Per region (labels from regionmap.py):
  ink edges   qgate (a)'s edge measure (non-max-suppressed luma gradient, 10-90 % rise along the gradient,
              dark end <= 70 luma, contrast >= 60), every edge point assigned to the region of its DARK side
              (the label 1.5 px into the dark side): median and p75 rise (px), median ink luma at the dark end,
              number of edge points. Regions: liner, brow, mouth, nose, ink (outline, strands, jaw), shadow.
              'ink_hair' = the ink edges whose LIGHT side is hair (the strand lines and hair outline).
  sharpness   Laplacian variance of luma inside each fill region (1 px eroded: no outline edges) = texture /
              noise, and inside each region dilated 2 px (with its edges) = crispness.
  fills       mean HSV saturation and value, median Lab, local 3x3 std of luma in the eroded interior
              (cel flatness: v14's fills are flat, soft gradients and noise raise it), per region.
  freckles    count, mean area (px), mean / p90 contrast (luma below the local median), mean peak contrast,
              dot crispness = mean |Laplacian| at the dot centre / contrast, mean dot RGB and its hue.
  blush       mean blush strength over skin, area above 0.3, peak Lab a* minus the skin's 20th percentile.
  eyes        iris saturation / value, star highlight (iris pixels with V > 0.95, S < 0.25) count,
              Laplacian variance inside the eye openings (white + iris).
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import HEAD_BOX, hsv, jdump, jload, load_gray16, load_rgb, luma, rgb2lab
from regionmap import ID, LEGEND


def ink_edges_pos(rgb, box, ink_max=70.0, min_contrast=60.0, gmin=12.0, half=6.0, step=0.1, tol=0.6):
    """qgate.ink_edges with positions and gradient directions returned."""
    x0, y0, x1, y1 = box
    pad = int(half) + 3
    rp = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
    Y = luma(rp[y0:y1 + 2 * pad, x0:x1 + 2 * pad])
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    mag = np.hypot(gx, gy)
    ang = (np.rad2deg(np.arctan2(gy, gx)) + 180.0) % 180.0
    q = np.zeros_like(mag, dtype=np.int8)
    q[(ang >= 22.5) & (ang < 67.5)] = 1
    q[(ang >= 67.5) & (ang < 112.5)] = 2
    q[(ang >= 112.5) & (ang < 157.5)] = 3
    m = np.pad(mag, 1, mode='edge')
    H, W = mag.shape
    c = m[1:-1, 1:-1]
    nb = {0: (m[1:-1, 2:], m[1:-1, :-2]), 1: (m[2:, 2:], m[:-2, :-2]),
          2: (m[2:, 1:-1], m[:-2, 1:-1]), 3: (m[2:, :-2], m[:-2, 2:])}
    keep = np.zeros_like(mag, dtype=bool)
    for k, (a, b) in nb.items():
        sel = q == k
        keep |= sel & (c >= a) & (c >= b)
    keep &= mag >= gmin
    inner = np.zeros_like(keep)
    inner[pad:H - pad, pad:W - pad] = True
    keep &= inner
    ys, xs = np.nonzero(keep)
    nx = gx[ys, xs] / mag[ys, xs]
    ny = gy[ys, xs] / mag[ys, xs]
    t = np.arange(-half, half + step / 2, step)
    T = len(t)
    cidx = int(round(half / step))
    px = xs[:, None] + t[None, :] * nx[:, None]
    py = ys[:, None] + t[None, :] * ny[:, None]
    prof = ndi.map_coordinates(Y, [py.ravel(), px.ravel()], order=1, mode='nearest').reshape(len(ys), T)
    left = prof[:, :cidx + 1][:, ::-1]
    dl = left[:, 1:] - left[:, :-1]
    badl = dl > tol
    nl = np.where(badl.any(1), badl.argmax(1), dl.shape[1])
    right = prof[:, cidx:]
    dr = right[:, 1:] - right[:, :-1]
    badr = dr < -tol
    nr = np.where(badr.any(1), badr.argmax(1), dr.shape[1])
    kL = cidx - nl
    kR = cidx + nr
    idx = np.arange(T)[None, :]
    seg = (idx >= kL[:, None]) & (idx <= kR[:, None])
    lo = np.where(seg, prof, np.inf).min(1)
    hi = np.where(seg, prof, -np.inf).max(1)
    C = hi - lo
    ok = (lo <= ink_max) & (C >= min_contrast)
    out = []
    for i in np.nonzero(ok)[0]:
        p = np.maximum.accumulate(prof[i, kL[i]:kR[i] + 1])
        l10 = lo[i] + 0.1 * C[i]
        l90 = lo[i] + 0.9 * C[i]
        tt = t[kL[i]:kR[i] + 1]
        if p[-1] < l90 or p[0] > l10:
            continue
        t10 = np.interp(l10, p + np.arange(len(p)) * 1e-9, tt)
        t90 = np.interp(l90, p + np.arange(len(p)) * 1e-9, tt)
        X, Yp = xs[i] - pad + x0, ys[i] - pad + y0
        out.append((X, Yp, nx[i], ny[i], t90 - t10, lo[i], t[kL[i]], t[kR[i]]))
    return np.array(out)


def measure(img, labels, freckles=None, blush=None):
    rgb = load_rgb(img)
    lab = np.asarray(Image.open(labels))
    H, W = lab.shape
    Y = luma(rgb)
    h, s, v = hsv(rgb)
    res = dict(image=os.path.abspath(img), labels=os.path.abspath(labels))
    # ---- ink edges by region of the dark side
    E = ink_edges_pos(rgb, HEAD_BOX)
    ink_regions = {}
    if len(E):
        X, Yp, nx, ny, wid, lo, tl, tr = E.T
        # dark side is toward -gradient (luma rises along +gradient)
        dx = np.clip(np.rint(X - 1.5 * nx).astype(int), 0, W - 1)
        dy = np.clip(np.rint(Yp - 1.5 * ny).astype(int), 0, H - 1)
        lx = np.clip(np.rint(X + 2.5 * nx).astype(int), 0, W - 1)
        ly = np.clip(np.rint(Yp + 2.5 * ny).astype(int), 0, H - 1)
        dark_lab = lab[dy, dx]
        light_lab = lab[ly, lx]
        ink_ids = [ID[n] for n in ('liner', 'brow', 'mouth', 'nose', 'ink', 'shadow', 'iris', 'white')]
        inside = lab[np.clip(np.rint(Yp).astype(int), 0, H - 1), np.clip(np.rint(X).astype(int), 0, W - 1)] != ID['keep']
        groups = {n: inside & (dark_lab == ID[n]) for n in ('liner', 'brow', 'mouth', 'nose', 'ink', 'shadow')}
        groups['ink_hair'] = inside & np.isin(dark_lab, [ID['ink'], ID['shadow']]) & (light_lab == ID['hair'])
        groups['ink_skin'] = inside & np.isin(dark_lab, [ID['ink'], ID['shadow']]) & np.isin(light_lab, [ID['skin'], ID['freckle']])
        groups['ink_visor'] = inside & np.isin(dark_lab, [ID['ink'], ID['shadow']]) & (light_lab == ID['visor'])
        groups['all_head'] = inside
        for n, g in groups.items():
            if g.sum() < 5:
                ink_regions[n] = dict(n=int(g.sum()))
                continue
            ink_regions[n] = dict(n=int(g.sum()), rise_med=round(float(np.median(wid[g])), 3),
                                  rise_p75=round(float(np.percentile(wid[g], 75)), 3),
                                  rise_p90=round(float(np.percentile(wid[g], 90)), 3),
                                  ink_luma_med=round(float(np.median(lo[g])), 1))
    res['ink_edges'] = ink_regions
    # ---- fills
    Lp = cv2.Laplacian(Y, cv2.CV_64F, ksize=1)
    loc_std = np.sqrt(np.maximum(ndi.uniform_filter(Y ** 2, 3) - ndi.uniform_filter(Y, 3) ** 2, 0))
    lab_cie = None
    fills = {}
    for n in ('hair', 'skin', 'visor', 'white', 'iris', 'rim', 'bg'):
        m = lab == ID[n]
        if m.sum() < 20:
            continue
        me = ndi.binary_erosion(m, iterations=1)
        md = ndi.binary_dilation(m, iterations=2) & (lab != ID['keep'])
        if me.sum() < 10:
            me = m
        x0, y0, x1, y1 = HEAD_BOX
        if lab_cie is None:
            lab_cie = np.zeros_like(rgb)
            lab_cie[y0:y1, x0:x1] = rgb2lab(rgb[y0:y1, x0:x1])
        Lm = np.median(lab_cie[me], 0)
        fills[n] = dict(px=int(m.sum()), sat=round(float(s[me].mean()), 4), val=round(float(v[me].mean()), 4),
                        lab_med=[round(float(x), 2) for x in Lm],
                        chroma_med=round(float(np.hypot(Lm[1], Lm[2])), 2),
                        flat_std3_med=round(float(np.median(loc_std[me])), 3),
                        flat_std3_mean=round(float(np.mean(loc_std[me])), 3),
                        lap_var_interior=round(float(Lp[me].var()), 1),
                        lap_var_with_edges=round(float(Lp[md].var()), 1))
    res['fills'] = fills
    # ---- eyes
    eye = np.isin(lab, [ID['white'], ID['iris']])
    iris = lab == ID['iris']
    res['eyes'] = dict(iris_px=int(iris.sum()), iris_sat=round(float(s[iris & (s > 0.2)].mean()), 4) if iris.any() else None,
                       iris_val=round(float(v[iris & (s > 0.2)].mean()), 4) if iris.any() else None,
                       star_px=int((iris & (v > 0.95) & (s < 0.25)).sum()),
                       lap_var_openings=round(float(Lp[ndi.binary_dilation(eye, iterations=1)].var()), 1) if eye.any() else None,
                       liner_luma_med=round(float(np.median(Y[lab == ID['liner']])), 1) if (lab == ID['liner']).any() else None,
                       liner_px=int((lab == ID['liner']).sum()), brow_px=int((lab == ID['brow']).sum()),
                       brow_luma_med=round(float(np.median(Y[lab == ID['brow']])), 1) if (lab == ID['brow']).any() else None)
    # ---- freckles
    if freckles and os.path.exists(freckles):
        D = jload(freckles)
        if D:
            bgY = cv2.medianBlur(np.clip(Y, 0, 255).astype(np.uint8), 11).astype(float)
            crisp, cols, areas = [], [], []
            for d in D:
                x, y = int(round(d['x'])), int(round(d['y']))
                crisp.append(abs(Lp[y, x]) / max(d['contrast'], 1))
                win = (slice(y - 3, y + 4), slice(x - 3, x + 4))
                mm = (bgY[win] - Y[win]) >= 8
                if mm.any():
                    cols.append(rgb[win][mm].mean(0))
                areas.append(d['area'])
            col = np.mean(cols, 0) if cols else np.zeros(3)
            hh, ss, vv = hsv(col[None, None, :])
            con = np.array([d['contrast'] for d in D])
            res['freckles'] = dict(count=len(D), area_mean=round(float(np.mean(areas)), 2),
                                   area_med=float(np.median(areas)),
                                   contrast_mean=round(float(con.mean()), 2),
                                   contrast_p90=round(float(np.percentile(con, 90)), 2),
                                   peak_mean=round(float(np.mean([d['peak'] for d in D])), 2),
                                   crispness=round(float(np.mean(crisp)), 3),
                                   dot_rgb=[round(float(x), 1) for x in col],
                                   dot_hue=round(float(hh[0, 0]), 1), dot_sat=round(float(ss[0, 0]), 3))
    # ---- blush
    if blush and os.path.exists(blush):
        b = load_gray16(blush)
        sk = np.isin(lab, [ID['skin'], ID['freckle']])
        res['blush'] = dict(mean_over_skin=round(float(b[sk].mean()), 4), area_gt_03=int((b > 0.3).sum()),
                            area_gt_05=int((b > 0.5).sum()))
        if lab_cie is not None and sk.any():
            a_ = lab_cie[..., 1][sk]
            res['blush']['a_star_p20'] = round(float(np.percentile(a_, 20)), 2)
            res['blush']['a_star_p95'] = round(float(np.percentile(a_, 95)), 2)
            res['blush']['a_star_range'] = round(float(np.percentile(a_, 95) - np.percentile(a_, 20)), 2)
    return res


def table(paths):
    R = [jload(p) for p in paths]
    names = [os.path.basename(p).replace('_gap.json', '') for p in paths]
    rows = []

    def add(label, f):
        vals = []
        for r in R:
            try:
                vals.append(f(r))
            except Exception:
                vals.append('-')
        rows.append([label] + ['%s' % v for v in vals])
    for g in ('all_head', 'liner', 'brow', 'mouth', 'nose', 'ink_skin', 'ink_hair', 'ink_visor', 'shadow'):
        add('ink %s rise med/p75 (px)' % g, lambda r, g=g: '%.2f / %.2f' % (r['ink_edges'][g]['rise_med'], r['ink_edges'][g]['rise_p75']))
        add('ink %s luma med (n)' % g, lambda r, g=g: '%.1f (%d)' % (r['ink_edges'][g]['ink_luma_med'], r['ink_edges'][g]['n']))
    for n in ('skin', 'hair', 'visor', 'iris', 'white', 'rim'):
        add('%s sat / val' % n, lambda r, n=n: '%.3f / %.3f' % (r['fills'][n]['sat'], r['fills'][n]['val']))
        add('%s Lab med' % n, lambda r, n=n: '%s' % r['fills'][n]['lab_med'])
        add('%s flatness std3 med' % n, lambda r, n=n: '%.2f' % r['fills'][n]['flat_std3_med'])
        add('%s Laplacian var interior / with edges' % n,
            lambda r, n=n: '%.0f / %.0f' % (r['fills'][n]['lap_var_interior'], r['fills'][n]['lap_var_with_edges']))
    add('eyes iris sat / val', lambda r: '%.3f / %.3f' % (r['eyes']['iris_sat'], r['eyes']['iris_val']))
    add('eyes star px / lap var openings', lambda r: '%d / %.0f' % (r['eyes']['star_px'], r['eyes']['lap_var_openings']))
    add('liner luma med / brow luma med', lambda r: '%.1f / %.1f' % (r['eyes']['liner_luma_med'], r['eyes']['brow_luma_med']))
    add('freckles count / area mean', lambda r: '%d / %.1f' % (r['freckles']['count'], r['freckles']['area_mean']))
    add('freckles contrast mean / p90 / peak', lambda r: '%.1f / %.1f / %.1f' % (r['freckles']['contrast_mean'], r['freckles']['contrast_p90'], r['freckles']['peak_mean']))
    add('freckles crispness |Lap|/contrast', lambda r: '%.3f' % r['freckles']['crispness'])
    add('freckles dot RGB (hue)', lambda r: '%s (%.0f)' % (r['freckles']['dot_rgb'], r['freckles']['dot_hue']))
    add('blush mean / area>0.3', lambda r: '%.3f / %d' % (r['blush']['mean_over_skin'], r['blush']['area_gt_03']))
    add('blush a* p20 / p95 / range', lambda r: '%.1f / %.1f / %.1f' % (r['blush']['a_star_p20'], r['blush']['a_star_p95'], r['blush']['a_star_range']))
    w0 = max(len(r[0]) for r in rows)
    ws = [max(len(n), max(len(r[i + 1]) for r in rows)) for i, n in enumerate(names)]
    print('| ' + 'measure'.ljust(w0) + ' | ' + ' | '.join(n.ljust(w) for n, w in zip(names, ws)) + ' |')
    print('|' + '-' * (w0 + 2) + '|' + '|'.join('-' * (w + 2) for w in ws) + '|')
    for r in rows:
        print('| ' + r[0].ljust(w0) + ' | ' + ' | '.join(v.ljust(w) for v, w in zip(r[1:], ws)) + ' |')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--img')
    ap.add_argument('--labels')
    ap.add_argument('--freckles')
    ap.add_argument('--blush')
    ap.add_argument('--json')
    ap.add_argument('--table', nargs='+')
    a = ap.parse_args()
    if a.table:
        table(a.table)
        return
    r = measure(a.img, a.labels, a.freckles, a.blush)
    if a.json:
        jdump(a.json, r)
    print(json.dumps({k: r[k] for k in ('ink_edges', 'eyes')}, indent=1)[:3000])


if __name__ == '__main__':
    main()
