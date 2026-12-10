#!/usr/bin/env python3
"""qgate.py - M1c quality gate for Taylor's front-view face.

Usage:
  python qgate.py <candidate.png> [--ref REF.png] [--mask allowed_mask.png]
                  [--json out.json] [--tol 0] [--quiet]

Compares the candidate's face against the reference (default: v14 clothed;
v14 bare if the candidate file name contains "bare"). Both images must be
1696x2528 and in the v14 frame (same body position).

Checks (thresholds from DECISIONS.md M1c):
  a  ink edge width   median 10-90 % rise distance across dark-ink edges,
                      measured along the gradient.  cand <= ref + 0.15 px
                      Added (same family): the 75th percentile of that width
                      (<= ref + 0.15 px) and the ink blackness (median luma at
                      the dark end of those edges, <= ref + 8 levels). The
                      median alone does not catch v15face (+0.09 px): about
                      half of all edges sit at the measuring floor of a 1-px
                      anti-aliased edge. v15face's softness is in the softer
                      quarter of its edges (+0.31 px) and in grey ink.
  b  Laplacian var    variance of the 3x3 Laplacian of luma in the face box,
                      skipping the v14 jaw-wedge zone in both images (the goal
                      removes the wedge; it alone is ~5 % of the variance).
                      cand >= 0.95 * ref
  c  freckles         dot count and mean dot contrast in the cheek band.
                      count >= ref and contrast >= ref. Contrast is the mean
                      over the strongest K dots, K = the reference's count
                      (missing dots count as 0), so added faint dots cannot
                      pull it down and lost dots cannot hide.
  d  saturation       mean HSV saturation of face skin and of the irises.
                      |cand - ref| / ref <= 0.03 for each
  e  outside mask     pixels that differ from the reference outside the
                      allowed head/neck/hair mask.  count == 0
Extra lines marked INFO are printed for context and do not gate.

Boxes are fixed in image coordinates. They were set from the v14 landmarks
(measure/v14_landmarks.json) with an 8 px allowance for the face to move
while it is straightened. The same box is used for the reference and the
candidate, so a straightened face is measured on the same footing.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))      # .../taylor
REF_CLOTHED = os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png')
REF_BARE = os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png')
DEF_MASK = os.path.join(ROOT, 'fix16', 'front', 'measure', 'allowed_mask.png')

# Regions (x0, y0, x1, y1), end exclusive. v14 features span x 700-898
# (liner wing tips), y 222 (brow tops) to 421 (bottom of the jaw wedge).
FACE_BOX = (682, 207, 919, 433)
# Cheek band: under the eyes to below the nose tip, both cheeks and the nose.
CHEEK_BAND = (690, 276, 920, 352)
# Eye band used to find iris pixels.
EYE_BAND = (690, 232, 915, 302)

# The black wedge under v14's image-right jaw. The goal removes it, and its
# hard edges carry ~5 % of the face box's Laplacian energy, so an honest fix
# would fail (b) on that alone. (a) and (b) skip this zone in BOTH images.
# The new jaw line's quality is still covered by the edges just outside it
# and by the visual 3x check.
WEDGE_ZONE = [(794, 400), (888, 332), (908, 330), (906, 356), (826, 430), (798, 426)]

THR = dict(edge_width_plus=0.15, edge_p75_plus=0.15, ink_level_plus=8.0,
           lap_ratio=0.95, sat_rel=0.03)


def region_mask(box, pad=0, exclude_wedge=True):
    """Boolean mask over crop(box, pad): True where a pixel is measured."""
    x0, y0, x1, y1 = box
    W, H = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    m = np.ones((H, W), bool)
    if exclude_wedge:
        z = np.zeros((H, W), np.uint8)
        pts = np.array([[x - x0 + pad, y - y0 + pad] for x, y in WEDGE_ZONE], np.int32)
        cv2.fillPoly(z, [pts], 1)
        m &= z == 0
    return m


# ----------------------------------------------------------------- helpers
def load_rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float64)


def luma(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def hsv_sv(rgb):
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    return s, mx / 255.0


def hue_deg(rgb):
    u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    h = cv2.cvtColor(u8[None] if u8.ndim == 2 else u8, cv2.COLOR_RGB2HSV_FULL)[..., 0]
    return h.astype(np.float64) * 360.0 / 256.0


def crop(a, box, pad=0):
    x0, y0, x1, y1 = box
    return a[y0 - pad:y1 + pad, x0 - pad:x1 + pad]


# ------------------------------------------------------- (a) ink edge width
def ink_edges(rgb, box=FACE_BOX, ink_max=70.0, min_contrast=60.0, gmin=12.0,
              half=6.0, step=0.1, tol=0.6, exclude_wedge=True):
    """Return widths (px) of 10-90 % rises at dark-ink edges, plus ink levels.

    Edge points: non-max-suppressed Sobel gradient maxima of luma.
    Profile: bilinear samples along the gradient (dark -> light), +-half px.
    From the edge point the profile is followed while it keeps falling
    (dark side) and while it keeps rising (light side). lo/hi are the ends.
    The edge counts when lo <= ink_max (black ink) and hi - lo >= min_contrast.
    """
    pad = int(half) + 3
    Y = luma(crop(rgb, box, pad))
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    mag = np.hypot(gx, gy)
    # non-maximum suppression along the quantised gradient direction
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
    keep &= inner & region_mask(box, pad, exclude_wedge)
    ys, xs = np.nonzero(keep)
    if len(ys) == 0:
        return np.array([]), np.array([]), 0
    nx = gx[ys, xs] / mag[ys, xs]
    ny = gy[ys, xs] / mag[ys, xs]
    t = np.arange(-half, half + step / 2, step)
    T = len(t)
    cidx = int(round(half / step))
    px = xs[:, None] + t[None, :] * nx[:, None]
    py = ys[:, None] + t[None, :] * ny[:, None]
    prof = ndi.map_coordinates(Y, [py.ravel(), px.ravel()], order=1,
                               mode='nearest').reshape(len(ys), T)
    # walk to the dark side (indices below cidx) while the profile falls
    left = prof[:, :cidx + 1][:, ::-1]
    dl = left[:, 1:] - left[:, :-1]          # should stay <= tol
    badl = dl > tol
    nl = np.where(badl.any(1), badl.argmax(1), dl.shape[1])
    right = prof[:, cidx:]
    dr = right[:, 1:] - right[:, :-1]        # should stay >= -tol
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
    widths = []
    levels = []
    for i in np.nonzero(ok)[0]:
        p = prof[i, kL[i]:kR[i] + 1]
        p = np.maximum.accumulate(p)            # monotone envelope
        l10 = lo[i] + 0.1 * C[i]
        l90 = lo[i] + 0.9 * C[i]
        tt = t[kL[i]:kR[i] + 1]
        if p[-1] < l90 or p[0] > l10:
            continue
        t10 = np.interp(l10, p + np.arange(len(p)) * 1e-9, tt)
        t90 = np.interp(l90, p + np.arange(len(p)) * 1e-9, tt)
        widths.append(t90 - t10)
        levels.append(lo[i])
    return np.array(widths), np.array(levels), int(ok.sum())


# --------------------------------------------------- (b) Laplacian variance
def lap_var(rgb, box=FACE_BOX, exclude_wedge=True):
    Y = luma(crop(rgb, box, 4))
    L = cv2.Laplacian(Y, cv2.CV_64F, ksize=1)[4:-4, 4:-4]
    return float(L[region_mask(box, 0, exclude_wedge)].var())


def grad_energy(rgb, box=FACE_BOX, exclude_wedge=True):
    Y = luma(crop(rgb, box, 4))
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    g = (gx ** 2 + gy ** 2)[4:-4, 4:-4]
    return float(g[region_mask(box, 0, exclude_wedge)].mean())


# ------------------------------------------------------------ (c) freckles
def freckles(rgb, band=CHEEK_BAND, min_diff=14.0, max_area=60, max_dim=12):
    """Detect freckle dots: small reddish-brown spots darker than the local
    skin. Returns dict with count, mean contrast, list of dots."""
    pad = 10
    sub = crop(rgb, band, pad)
    u8 = np.clip(sub, 0, 255).astype(np.uint8)
    bg = np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., k]), 11)
                   for k in range(3)], -1).astype(np.float64)
    Y = luma(sub)
    bY = luma(bg)
    diff = bY - Y
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    bR, bG = bg[..., 0], bg[..., 1]
    skin_bg = (bR - bG >= 35) & (bR >= 160) & (bY >= 120)
    # skin or freckle colour; everything else (hair, ink, eye, highlights)
    # is "not skin". Dots must sit >= 3 px from any not-skin pixel, so the
    # shading along the lock edge, the nose line and the face outline do
    # not count.
    skinish = (R - G >= 40) & (R - B >= 55) & (Y >= 60)
    near_other = ndi.binary_dilation(~skinish, iterations=3)
    reddish = (R - G >= 25) & (R > B)
    cand = (diff >= min_diff) & skin_bg & ~near_other & reddish & (Y >= 50)
    # strokes: larger dark marks (nose line, nostril dash, lid creases) found
    # with the same contrast rule but without the skin-distance rule. Dots
    # within 3 px of a stroke are not freckles.
    dark = (diff >= min_diff) & (Y >= 30)
    slab, sn = ndi.label(dark, structure=np.ones((3, 3)))
    stroke = np.zeros_like(dark)
    if sn:
        for i, sl in enumerate(ndi.find_objects(slab)):
            mm = slab[sl] == i + 1
            a_ = int(mm.sum())
            dim = max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)
            el = 1.0
            if a_ >= 4:
                yy_, xx_ = np.nonzero(mm)
                ev = np.linalg.eigvalsh(np.cov(np.stack([xx_, yy_]).astype(float)) + 1e-3 * np.eye(2))
                el = float(np.sqrt(ev[1] / ev[0]))
            if a_ > max_area or dim > max_dim or (a_ > 12 and el > 3.0):
                stroke[sl] |= mm
    cand &= ~ndi.binary_dilation(stroke, iterations=3)
    lab, n = ndi.label(cand, structure=np.ones((3, 3)))
    dots = []
    H, W = cand.shape
    if n:
        objs = ndi.find_objects(lab)
        for i, sl in enumerate(objs):
            m = lab[sl] == i + 1
            area = int(m.sum())
            hgt = sl[0].stop - sl[0].start
            wid = sl[1].stop - sl[1].start
            if area > max_area or max(hgt, wid) > max_dim:
                continue
            yy, xx = np.nonzero(m)
            if area >= 4:                      # drop streaks (elongation > 3)
                ev = np.linalg.eigvalsh(np.cov(np.stack([xx, yy]).astype(float)) + 1e-3 * np.eye(2))
                if np.sqrt(ev[1] / ev[0]) > 3.0:
                    continue
            cy = yy.mean() + sl[0].start
            cx = xx.mean() + sl[1].start
            if not (pad <= cy < H - pad and pad <= cx < W - pad):
                continue
            d = diff[sl][m]
            dots.append(dict(x=float(cx - pad + band[0]), y=float(cy - pad + band[1]),
                             area=area, contrast=float(d.mean()), peak=float(d.max())))
    cnt = len(dots)
    con = float(np.mean([d['contrast'] for d in dots])) if dots else 0.0
    peak = float(np.mean([d['peak'] for d in dots])) if dots else 0.0
    return dict(count=cnt, contrast=con, peak=peak, dots=dots)


# ---------------------------------------------------------- (d) saturation
def skin_iris_sat(rgb, box=FACE_BOX, eye_band=EYE_BAND):
    sub = crop(rgb, box)
    S, V = hsv_sv(sub)
    Y = luma(sub)
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    ink = Y < 60
    near_ink = ndi.binary_dilation(ink, iterations=2)
    u8 = np.clip(sub, 0, 255).astype(np.uint8)
    bgY = luma(np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., k]), 7)
                         for k in range(3)], -1).astype(np.float64))
    spot = (bgY - Y) >= 14
    skin = (R - G >= 35) & (R >= 150) & (Y >= 110) & (G > B) & ~near_ink & ~spot
    es = crop(rgb, eye_band)
    eS, eV = hsv_sv(es)
    eH = hue_deg(es)
    iris = (eH >= 150) & (eH <= 205) & (eS >= 0.35) & (eV >= 0.35)
    out = dict(skin_sat=float(S[skin].mean()) if skin.any() else 0.0,
               skin_px=int(skin.sum()),
               skin_val=float(V[skin].mean()) if skin.any() else 0.0,
               iris_sat=float(eS[iris].mean()) if iris.any() else 0.0,
               iris_px=int(iris.sum()),
               iris_val=float(eV[iris].mean()) if iris.any() else 0.0)
    return out


# ------------------------------------------------------- (e) outside mask
def outside_mask(cand, ref, mask, tol=0):
    d = np.abs(cand - ref).max(-1) > tol
    changed_total = int(d.sum())
    out = d & ~mask
    n_out = int(out.sum())
    boxes = []
    if n_out:
        grp = ndi.binary_dilation(out, iterations=3)
        lab, n = ndi.label(grp)
        for i, sl in enumerate(ndi.find_objects(lab)):
            cnt = int((out[sl] & (lab[sl] == i + 1)).sum())
            boxes.append(dict(x0=sl[1].start, y0=sl[0].start, x1=sl[1].stop - 1,
                              y1=sl[0].stop - 1, px=cnt))
        boxes.sort(key=lambda b: -b['px'])
    inside = d & mask
    return dict(changed_total=changed_total, changed_inside=int(inside.sum()),
                outside=n_out, boxes=boxes[:12], n_boxes=len(boxes))


# ------------------------------------------------------------------ report
def measure(rgb):
    w, lv, n_edges = ink_edges(rgb)
    fr = freckles(rgb)
    sat = skin_iris_sat(rgb)
    return dict(
        edge_width_median=float(np.median(w)) if len(w) else float('nan'),
        edge_width_p75=float(np.percentile(w, 75)) if len(w) else float('nan'),
        edge_points=int(len(w)),
        ink_level_median=float(np.median(lv)) if len(lv) else float('nan'),
        lap_var=lap_var(rgb),
        lap_var_full=lap_var(rgb, exclude_wedge=False),
        grad_energy=grad_energy(rgb),
        freckle_count=fr['count'], freckle_contrast=fr['contrast'],
        freckle_peak=fr['peak'],
        skin_sat=sat['skin_sat'], iris_sat=sat['iris_sat'],
        skin_val=sat['skin_val'], iris_val=sat['iris_val'],
        skin_px=sat['skin_px'], iris_px=sat['iris_px'],
        _dots=fr['dots'])


def topk_contrast(dots, k):
    """Mean contrast of the k strongest dots; missing dots count as 0."""
    c = sorted((d['contrast'] for d in dots), reverse=True)[:k]
    c += [0.0] * (k - len(c))
    return float(np.mean(c)) if c else 0.0


def default_ref(cand_path):
    return REF_BARE if 'bare' in os.path.basename(cand_path).lower() else REF_CLOTHED


def run(cand_path, ref_path=None, mask_path=DEF_MASK, tol=0, quiet=False):
    ref_path = ref_path or default_ref(cand_path)
    cand = load_rgb(cand_path)
    ref = load_rgb(ref_path)
    if cand.shape != ref.shape:
        raise SystemExit('size mismatch: %s vs %s' % (cand.shape, ref.shape))
    mr = measure(ref)
    mc = measure(cand)
    checks = []

    def add(key, name, ok, refv, candv, rule, info=False):
        checks.append(dict(key=key, name=name, result=('INFO' if info else ('PASS' if ok else 'FAIL')),
                           ref=refv, cand=candv, rule=rule))

    lim = mr['edge_width_median'] + THR['edge_width_plus']
    add('a', 'ink edge width, median 10-90 % (px)  [M1c]', mc['edge_width_median'] <= lim,
        round(mr['edge_width_median'], 3), round(mc['edge_width_median'], 3),
        '<= %.3f (ref + 0.15)' % lim)
    lim = mr['edge_width_p75'] + THR['edge_p75_plus']
    add('a', 'ink edge width, 75th percentile (px)  [added]', mc['edge_width_p75'] <= lim,
        round(mr['edge_width_p75'], 3), round(mc['edge_width_p75'], 3),
        '<= %.3f (ref + 0.15)' % lim)
    lim = mr['ink_level_median'] + THR['ink_level_plus']
    add('a', 'ink blackness, median ink luma (lower = blacker)  [added]',
        mc['ink_level_median'] <= lim, round(mr['ink_level_median'], 1),
        round(mc['ink_level_median'], 1), '<= %.1f (ref + 8)' % lim)
    add('a.i', 'ink edges counted', True, mr['edge_points'], mc['edge_points'], 'context', info=True)
    r = mc['lap_var'] / mr['lap_var'] if mr['lap_var'] else 0
    add('b', 'Laplacian variance (face box minus wedge zone)', r >= THR['lap_ratio'], round(mr['lap_var'], 1),
        round(mc['lap_var'], 1), '>= 95 %% of ref (cand = %.1f %%)' % (100 * r))
    rf = mc['lap_var_full'] / mr['lap_var_full'] if mr['lap_var_full'] else 0
    add('b.i', 'Laplacian variance (whole face box, wedge included)', True, round(mr['lap_var_full'], 1),
        round(mc['lap_var_full'], 1), 'context (cand = %.1f %%)' % (100 * rf), info=True)
    sr = (mc['lap_var'] / max(mc['grad_energy'], 1e-9)) / (mr['lap_var'] / max(mr['grad_energy'], 1e-9))
    add('b.i', 'Laplacian var / gradient energy (content-normalised sharpness)', True,
        round(mr['lap_var'] / mr['grad_energy'], 3), round(mc['lap_var'] / mc['grad_energy'], 3),
        'context (cand = %.1f %% of ref)' % (100 * sr), info=True)
    add('c', 'freckle dot count (cheek band)', mc['freckle_count'] >= mr['freckle_count'],
        mr['freckle_count'], mc['freckle_count'], '>= ref')
    # contrast over the strongest K dots, K = ref count, so extra faint dots
    # in the candidate cannot pull its mean down (and cannot hide weak ones).
    K = max(mr['freckle_count'], 1)
    rc = topk_contrast(mr['_dots'], K)
    cc = topk_contrast(mc['_dots'], K)
    add('c', 'freckle mean contrast, strongest %d dots (luma levels)' % K, cc >= rc - 1e-9,
        round(rc, 2), round(cc, 2), '>= ref')
    add('c.i', 'freckle mean contrast, all dots', True, round(mr['freckle_contrast'], 2),
        round(mc['freckle_contrast'], 2), 'context', info=True)
    add('c.i', 'freckle mean peak contrast', True, round(mr['freckle_peak'], 2),
        round(mc['freckle_peak'], 2), 'context', info=True)
    for k, nm in (('skin_sat', 'skin saturation'), ('iris_sat', 'iris saturation')):
        rel = (mc[k] - mr[k]) / mr[k] if mr[k] else 1
        add('d', nm, abs(rel) <= THR['sat_rel'], round(mr[k], 4), round(mc[k], 4),
            'within 3 %% of ref (cand %+.1f %%)' % (100 * rel))
    add('d.i', 'skin value (brightness)', True, round(mr['skin_val'], 4), round(mc['skin_val'], 4),
        'context', info=True)
    add('d.i', 'iris value (brightness)', True, round(mr['iris_val'], 4), round(mc['iris_val'], 4),
        'context', info=True)
    if mask_path and os.path.exists(mask_path):
        mask = np.asarray(Image.open(mask_path).convert('L')) > 127
        om = outside_mask(cand, ref, mask, tol)
        add('e', 'pixels changed outside the allowed mask', om['outside'] == 0, 0, om['outside'],
            '== 0 (tol %d); changed inside mask: %d' % (tol, om['changed_inside']))
    else:
        om = None
        add('e', 'pixels changed outside the allowed mask', False, None, None,
            'mask not found: %s' % mask_path)
    gated = [c for c in checks if c['result'] != 'INFO']
    verdict = 'PASS' if all(c['result'] == 'PASS' for c in gated) else 'FAIL'
    if not quiet:
        print('qgate  candidate: %s' % cand_path)
        print('       reference: %s' % ref_path)
        print('       face box %s, cheek band %s' % (FACE_BOX, CHEEK_BAND))
        for c in checks:
            print('  [%s] %-4s %-58s ref %-10s cand %-10s %s' % (
                c['result'], c['key'], c['name'], c['ref'], c['cand'], c['rule']))
        if om and om['outside']:
            print('  outside-mask change boxes (x0,y0,x1,y1,px), largest first:')
            for b in om['boxes']:
                print('     (%d,%d,%d,%d) %d px' % (b['x0'], b['y0'], b['x1'], b['y1'], b['px']))
        print('VERDICT: %s' % verdict)
    res = dict(candidate=os.path.abspath(cand_path), reference=os.path.abspath(ref_path),
               mask=os.path.abspath(mask_path) if mask_path else None,
               face_box=FACE_BOX, cheek_band=CHEEK_BAND, thresholds=THR,
               verdict=verdict, checks=checks,
               ref_measure={k: v for k, v in mr.items() if not k.startswith('_')},
               cand_measure={k: v for k, v in mc.items() if not k.startswith('_')},
               outside_mask=om)
    return res, mr, mc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('candidate')
    ap.add_argument('--ref', default=None, help='reference (default v14 clothed, or v14 bare for *bare* files)')
    ap.add_argument('--mask', default=DEF_MASK, help='allowed-change mask (white = may change)')
    ap.add_argument('--json', default=None, help='write results here')
    ap.add_argument('--dots', default=None, help='write a freckle-dot overlay PNG (candidate) here')
    ap.add_argument('--tol', type=int, default=0, help='per-channel tolerance for the outside-mask check')
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    res, mr, mc = run(a.candidate, a.ref, a.mask, a.tol, a.quiet)
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(res, f, indent=1, default=float)
    if a.dots:
        img = Image.open(a.candidate).convert('RGB')
        x0, y0, x1, y1 = CHEEK_BAND
        sc = 4
        cr = img.crop((x0, y0, x1, y1)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
        from PIL import ImageDraw
        d = ImageDraw.Draw(cr)
        for dt in mc['_dots']:
            cx, cy = (dt['x'] - x0 + 0.5) * sc, (dt['y'] - y0 + 0.5) * sc
            r = 2.2 * sc
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 255, 0))
        cr.save(a.dots)
    sys.exit(0 if res['verdict'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
