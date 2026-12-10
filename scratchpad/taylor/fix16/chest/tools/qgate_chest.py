#!/usr/bin/env python3
"""qgate_chest.py - quality gate for the fix16 front-chest candidates.

Usage:
  python qgate_chest.py <candidate.png> --ref <v14 same type> [--mask allowed_mask.png]
                        [--json out.json] [--quiet]

--ref defaults to fix14/front/bare_v14.png when the candidate's file name
contains "bare", else fix14/front/clothed_v14.png. Images: 1696x2528, v14 frame.
The measured region ("chest region") is the allowed mask dilated by 3 px, the
same pixels in the candidate and in the reference.

Gated checks (all must PASS):
  a1 ink edge width    median 10-90 % rise across dark-ink edges, measured along
                       the gradient with sub-pixel sampling.     cand <= ref + 0.15 px
  a2 ink edge width    75th percentile of the same widths.      cand <= ref + 0.15 px
                       (the median alone sits near the 1-px floor; softness shows
                       first in the softer quarter, as found by the face gate)
  a3 ink blackness     median luma at the dark end of those edges. cand <= ref + 8
  b1 Laplacian var     "in unchanged-style areas": 12x12 tiles of the chest region
                       whose content is the same in both images (tile mean colour
                       moved <= 6 per channel - a blur keeps it, a moved or new line
                       does not - and dark-pixel count within x0.5-1.6), skipping
                       flat tiles (ref Laplacian variance < 20). Sum of the
                       candidate's 3x3-Laplacian variances over those tiles / the
                       reference's.                  >= 0.95, with >= 20 matched tiles
                       (fewer = too much was replaced to vouch for it: FAIL, review).
  c  skin saturation   median HSV saturation of skin pixels per luma bin (10 levels),
                       weighted mean relative difference over bins present in both.
                       Same palette = same saturation at the same brightness, so a
                       new shadow is allowed but a washed-out or oversaturated skin
                       is not.                                    |rel| <= 3 %
  d  outside mask      pixels that differ from the reference outside the allowed
                       mask (any channel, tolerance 0).           == 0, boxes listed
  e  seams             along the mask edge: inner-ring pixels changed by > 10 that
                       also make a step to the unchanged outside neighbour > 10
                       levels above the reference's step; runs along the contour,
                       plus 15-px windows whose mean luma shift on the 3-px inner
                       ring has |median| > 6 with >= 60 % of the ring shifted.
                                              longest run < 6 px and no window flagged
INFO lines (not gated): plain mean skin saturation, Laplacian variance of the whole
region (raw and divided by gradient energy) and of the ink band, changed pixels
inside the mask, flat-skin grain. (The whole-region and ink-band ratios move with the
mix of thick and thin lines and with ink/skin contrast, so a crisp redraw with the
target's 2.5-3.5 px lines can read 8-10 % lower; they are context, not gates.)
Exit code 0 = PASS, 1 = FAIL.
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
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
REF_CLOTHED = os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png')
REF_BARE = os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png')
DEF_MASK = os.path.join(HERE, '..', 'measure', 'allowed_mask.png')
THR = dict(edge_width_plus=0.15, edge_p75_plus=0.15, ink_level_plus=8.0, lap_ratio=0.95,
           min_tiles=20, sat_rel=0.03, seam_delta=10.0, seam_excess=10.0, seam_run=6,
           seam_window=15, seam_window_shift=6.0)


def load_rgb(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def region_from_mask(mask, grow=3):
    return ndi.binary_dilation(mask, iterations=grow)


def bbox(m, pad=8):
    ys, xs = np.nonzero(m)
    return max(0, xs.min() - pad), max(0, ys.min() - pad), xs.max() + pad + 1, ys.max() + pad + 1


# ------------------------------------------------------------ a: ink edges
def ink_edges(rgb, region, ink_max=70.0, min_contrast=60.0, gmin=12.0, half=6.0, step=0.1, tol=0.6):
    x0, y0, x1, y1 = bbox(region, int(half) + 4)
    Y = luma(rgb[y0:y1, x0:x1])
    R = region[y0:y1, x0:x1]
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    mag = np.hypot(gx, gy)
    ang = (np.rad2deg(np.arctan2(gy, gx)) + 180.0) % 180.0
    q = np.zeros_like(mag, dtype=np.int8)
    q[(ang >= 22.5) & (ang < 67.5)] = 1
    q[(ang >= 67.5) & (ang < 112.5)] = 2
    q[(ang >= 112.5) & (ang < 157.5)] = 3
    m = np.pad(mag, 1, mode='edge')
    c = m[1:-1, 1:-1]
    nb = {0: (m[1:-1, 2:], m[1:-1, :-2]), 1: (m[2:, 2:], m[:-2, :-2]),
          2: (m[2:, 1:-1], m[:-2, 1:-1]), 3: (m[2:, :-2], m[:-2, 2:])}
    keep = np.zeros_like(mag, dtype=bool)
    for k, (a, b) in nb.items():
        sel = q == k
        keep |= sel & (c >= a) & (c >= b)
    keep &= (mag >= gmin) & R
    ys, xs = np.nonzero(keep)
    if len(ys) == 0:
        return np.array([]), np.array([])
    nx = gx[ys, xs] / mag[ys, xs]
    ny = gy[ys, xs] / mag[ys, xs]
    t = np.arange(-half, half + step / 2, step)
    T = len(t)
    ci = int(round(half / step))
    px = xs[:, None] + t[None, :] * nx[:, None]
    py = ys[:, None] + t[None, :] * ny[:, None]
    prof = ndi.map_coordinates(Y, [py.ravel(), px.ravel()], order=1, mode='nearest').reshape(len(ys), T)
    left = prof[:, :ci + 1][:, ::-1]
    dl = left[:, 1:] - left[:, :-1]
    badl = dl > tol
    nl = np.where(badl.any(1), badl.argmax(1), dl.shape[1])
    right = prof[:, ci:]
    dr = right[:, 1:] - right[:, :-1]
    badr = dr < -tol
    nr = np.where(badr.any(1), badr.argmax(1), dr.shape[1])
    kL, kR = ci - nl, ci + nr
    idx = np.arange(T)[None, :]
    seg = (idx >= kL[:, None]) & (idx <= kR[:, None])
    lo = np.where(seg, prof, np.inf).min(1)
    hi = np.where(seg, prof, -np.inf).max(1)
    C = hi - lo
    ok = (lo <= ink_max) & (C >= min_contrast)
    widths, levels = [], []
    for i in np.nonzero(ok)[0]:
        p = np.maximum.accumulate(prof[i, kL[i]:kR[i] + 1])
        tt = t[kL[i]:kR[i] + 1]
        l10, l90 = lo[i] + 0.1 * C[i], lo[i] + 0.9 * C[i]
        if p[-1] < l90 or p[0] > l10:
            continue
        e = np.arange(len(p)) * 1e-9
        widths.append(np.interp(l90, p + e, tt) - np.interp(l10, p + e, tt))
        levels.append(lo[i])
    return np.array(widths), np.array(levels)


# --------------------------------------------------------- b: sharpness
def lap_stats(rgb, region):
    x0, y0, x1, y1 = bbox(region, 4)
    Y = luma(rgb[y0:y1, x0:x1])
    R = region[y0:y1, x0:x1]
    L = cv2.Laplacian(Y, cv2.CV_64F, ksize=1)
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    G = gx ** 2 + gy ** 2
    ink = (Y < 70) & R
    band = ndi.binary_dilation(ink, iterations=2) & R
    return dict(lap_var_inkband=float(L[band].var()) if band.any() else 0.0,
                inkband_sharp=float(L[band].var() / max(G[band].mean(), 1e-9)) if band.any() else 0.0,
                inkband_px=int(band.sum()),
                lap_var_region=float(L[R].var()),
                grad_energy=float(G[R].mean()),
                sharp_ratio=float(L[R].var() / max(G[R].mean(), 1e-9)))


def tile_lap(cand, ref, region, T=12, mean_tol=6.0, min_struct=20.0):
    """Matched-tile Laplacian variance ("unchanged-style areas").
    Tiles of TxT px fully inside the region. A tile is the same style/content in both
    images when its mean colour moved <= mean_tol per channel (a blur keeps tile means; a
    moved or new line changes them) and its count of dark pixels (luma < 140) is within
    x0.5-x1.6 of the reference's. Over matched tiles whose reference Laplacian variance is
    >= min_struct (flat skin is skipped, its ratio is noise): sum var_cand / sum var_ref."""
    Yc, Yr = luma(cand), luma(ref)
    Lc = cv2.Laplacian(Yc, cv2.CV_64F, ksize=1)
    Lr = cv2.Laplacian(Yr, cv2.CV_64F, ksize=1)
    x0, y0, x1, y1 = bbox(region, 0)
    num = den = 0.0
    n_struct = n_match = 0
    for ty in range(y0, y1 - T + 1, T):
        for tx in range(x0, x1 - T + 1, T):
            if not region[ty:ty + T, tx:tx + T].all():
                continue
            vr = Lr[ty:ty + T, tx:tx + T].var()
            if vr < min_struct:
                continue
            n_struct += 1
            mc_ = cand[ty:ty + T, tx:tx + T].reshape(-1, 3).mean(0)
            mr_ = ref[ty:ty + T, tx:tx + T].reshape(-1, 3).mean(0)
            if np.abs(mc_ - mr_).max() > mean_tol:
                continue
            kc = (Yc[ty:ty + T, tx:tx + T] < 140).sum()
            kr = (Yr[ty:ty + T, tx:tx + T] < 140).sum()
            if kr > 4 and not (0.5 * kr <= kc <= 1.6 * kr):
                continue
            n_match += 1
            num += Lc[ty:ty + T, tx:tx + T].var()
            den += vr
    return dict(ratio=num / den if den else 0.0, matched=n_match, structured=n_struct)


# ------------------------------------------------------- c: saturation
def skin_px(rgb, region):
    R_, G_, B_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    Y = luma(rgb)
    ink = Y < 90
    near_ink = ndi.binary_dilation(ink, iterations=2)
    skin = region & (R_ - G_ >= 25) & (R_ >= 150) & (Y >= 110) & (G_ > B_) & ~near_ink
    return skin


def sat_curve(rgb, region):
    skin = skin_px(rgb, region)
    mx, mn = rgb.max(-1), rgb.min(-1)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    Y = luma(rgb)
    bins = {}
    for lo in range(100, 256, 10):
        sel = skin & (Y >= lo) & (Y < lo + 10)
        if sel.sum() >= 30:
            bins[lo] = (float(np.median(S[sel])), int(sel.sum()))
    return dict(bins=bins, mean=float(S[skin].mean()) if skin.any() else 0.0, px=int(skin.sum()))


def sat_compare(sc, sr):
    num, den = 0.0, 0.0
    for lo, (s_c, n_c) in sc['bins'].items():
        if lo in sr['bins']:
            s_r, n_r = sr['bins'][lo]
            w = min(n_c, n_r)
            num += w * (s_c - s_r) / max(s_r, 1e-6)
            den += w
    return num / den if den else 1.0


# ---------------------------------------------------- d: outside mask
def outside_mask(cand, ref, mask):
    d = np.abs(cand - ref).max(-1) > 0
    out = d & ~mask
    boxes = []
    if out.any():
        lab, n = ndi.label(ndi.binary_dilation(out, iterations=3))
        for i, sl in enumerate(ndi.find_objects(lab)):
            cnt = int((out[sl] & (lab[sl] == i + 1)).sum())
            boxes.append(dict(x0=int(sl[1].start), y0=int(sl[0].start), x1=int(sl[1].stop - 1),
                              y1=int(sl[0].stop - 1), px=cnt))
        boxes.sort(key=lambda b: -b['px'])
    return dict(outside=int(out.sum()), changed_inside=int((d & mask).sum()), boxes=boxes[:12], n_boxes=len(boxes))


# ------------------------------------------------------------ e: seams
def seams(cand, ref, mask):
    m8 = mask.astype(np.uint8)
    cnts, _ = cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    H, W = mask.shape
    dC = np.abs(cand - ref).max(-1)
    Yc, Yr = luma(cand), luma(ref)
    ring = mask & ~ndi.binary_erosion(mask, iterations=3)
    flagged_total, longest, boxes, windows = 0, 0, [], []
    blen = 0
    for cn in cnts:
        pts = cn[:, 0, :]
        blen += len(pts)
        flags = np.zeros(len(pts), bool)
        for i, (x, y) in enumerate(pts):
            if dC[y, x] <= THR['seam_delta']:
                continue
            best = 0.0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                qx, qy = x + dx, y + dy
                if 0 <= qx < W and 0 <= qy < H and not mask[qy, qx]:
                    sc = np.abs(cand[y, x] - cand[qy, qx]).max()
                    sr = np.abs(ref[y, x] - ref[qy, qx]).max()
                    best = max(best, sc - sr)
            flags[i] = best > THR['seam_excess']
        flagged_total += int(flags.sum())
        # runs along the contour (wrap-around), gaps of 1 bridged
        f = flags.copy()
        f[1:-1] |= flags[:-2] & flags[2:]
        if f.any():
            ff = np.concatenate([f, f])
            run, best_run, start, best_start = 0, 0, 0, 0
            for i, v in enumerate(ff):
                if v:
                    if run == 0:
                        start = i
                    run += 1
                    if run > best_run:
                        best_run, best_start = run, start
                else:
                    run = 0
            best_run = min(best_run, len(f))
            longest = max(longest, best_run)
            if best_run >= THR['seam_run']:
                seg = np.array([pts[(best_start + k) % len(pts)] for k in range(best_run)])
                boxes.append(dict(x0=int(seg[:, 0].min()), y0=int(seg[:, 1].min()), x1=int(seg[:, 0].max()),
                                  y1=int(seg[:, 1].max()), run=int(best_run)))
        # window test: mean signed luma shift on the 3-px inner ring near each window
        wlen = THR['seam_window']
        for s in range(0, len(pts), wlen):
            seg = pts[s:s + wlen]
            if len(seg) < wlen // 2:
                continue
            xs0, ys0 = seg[:, 0].min() - 3, seg[:, 1].min() - 3
            xs1, ys1 = seg[:, 0].max() + 4, seg[:, 1].max() + 4
            sub = ring[ys0:ys1, xs0:xs1]
            if sub.sum() < 10:
                continue
            dd = (Yc[ys0:ys1, xs0:xs1] - Yr[ys0:ys1, xs0:xs1])[sub]
            shift = float(np.median(dd))
            frac = float((np.abs(dd) > 4).mean())
            # a seam is a coherent tone step along the edge (most ring pixels shifted the same
            # way); a line that merely crosses or nears the edge touches only a few of them
            if abs(shift) > THR['seam_window_shift'] and frac >= 0.6:
                windows.append(dict(x0=int(xs0), y0=int(ys0), x1=int(xs1), y1=int(ys1), shift=round(shift, 1),
                                    frac=round(frac, 2)))
    return dict(boundary_px=int(blen), flagged=int(flagged_total), longest_run=int(longest),
                run_boxes=boxes[:12], windows=windows[:12], n_windows=len(windows))


def grain(rgb, region):
    """Flat-skin grain: std of (luma - 5x5 median) on skin pixels away from ink (INFO)."""
    x0, y0, x1, y1 = bbox(region, 4)
    sub = rgb[y0:y1, x0:x1]
    Y = luma(sub)
    med = ndi.median_filter(Y, size=5)
    skin = skin_px(rgb, region)[y0:y1, x0:x1]
    skin &= ~ndi.binary_dilation(Y < 120, iterations=3)
    return float((Y - med)[skin].std()) if skin.any() else 0.0


def measure(rgb, region):
    w, lv = ink_edges(rgb, region)
    out = dict(edge_width_median=float(np.median(w)) if len(w) else float('nan'),
               edge_width_p75=float(np.percentile(w, 75)) if len(w) else float('nan'),
               edge_points=int(len(w)),
               ink_level_median=float(np.median(lv)) if len(lv) else float('nan'))
    out.update(lap_stats(rgb, region))
    sc = sat_curve(rgb, region)
    out['_sat'] = sc
    out['skin_sat_mean'] = sc['mean']
    out['skin_px'] = sc['px']
    out['grain'] = grain(rgb, region)
    return out


def default_ref(p):
    return REF_BARE if 'bare' in os.path.basename(p).lower() else REF_CLOTHED


def run(cand_path, ref_path=None, mask_path=DEF_MASK, quiet=False):
    ref_path = ref_path or default_ref(cand_path)
    cand, ref = load_rgb(cand_path), load_rgb(ref_path)
    if cand.shape != ref.shape:
        raise SystemExit('size mismatch: %s vs %s' % (cand.shape, ref.shape))
    mask = np.asarray(Image.open(mask_path).convert('L')) > 127
    region = region_from_mask(mask, 3)
    mr, mc = measure(ref, region), measure(cand, region)
    checks = []

    def add(key, name, ok, rv, cv, rule, info=False):
        checks.append(dict(key=key, name=name, result='INFO' if info else ('PASS' if ok else 'FAIL'),
                           ref=rv, cand=cv, rule=rule))

    lim = mr['edge_width_median'] + THR['edge_width_plus']
    add('a1', 'ink edge width, median 10-90 % (px)', mc['edge_width_median'] <= lim,
        round(mr['edge_width_median'], 3), round(mc['edge_width_median'], 3), '<= %.3f (ref + 0.15)' % lim)
    lim = mr['edge_width_p75'] + THR['edge_p75_plus']
    add('a2', 'ink edge width, 75th percentile (px)', mc['edge_width_p75'] <= lim,
        round(mr['edge_width_p75'], 3), round(mc['edge_width_p75'], 3), '<= %.3f (ref + 0.15)' % lim)
    lim = mr['ink_level_median'] + THR['ink_level_plus']
    add('a3', 'ink blackness, median dark-end luma', mc['ink_level_median'] <= lim,
        round(mr['ink_level_median'], 1), round(mc['ink_level_median'], 1), '<= %.1f (ref + 8)' % lim)
    add('a.i', 'ink edges counted', True, mr['edge_points'], mc['edge_points'], 'context', info=True)
    tl = tile_lap(cand, ref, region)
    ok = tl['ratio'] >= THR['lap_ratio'] and tl['matched'] >= THR['min_tiles']
    add('b1', 'Laplacian variance, matched unchanged-style tiles', ok, 1.0, round(tl['ratio'], 3),
        '>= 0.95 of ref over %d matched of %d structured 12-px tiles (need >= %d)' % (
            tl['matched'], tl['structured'], THR['min_tiles']))
    r1 = mc['inkband_sharp'] / mr['inkband_sharp'] if mr['inkband_sharp'] else 0
    add('b.i', 'Laplacian var / grad energy, ink band', True,
        round(mr['inkband_sharp'], 3), round(mc['inkband_sharp'], 3), 'context (cand %.1f %%; moves with line thickness)' % (100 * r1), info=True)
    r0 = mc['lap_var_inkband'] / mr['lap_var_inkband'] if mr['lap_var_inkband'] else 0
    add('b.i', 'Laplacian variance, ink band (raw; falls with ink/skin contrast)', True,
        round(mr['lap_var_inkband'], 1), round(mc['lap_var_inkband'], 1), 'context (cand %.1f %%)' % (100 * r0), info=True)
    r2 = mc['sharp_ratio'] / mr['sharp_ratio'] if mr['sharp_ratio'] else 0
    add('b.i', 'Laplacian var / gradient energy, whole region', True,
        round(mr['sharp_ratio'], 3), round(mc['sharp_ratio'], 3), 'context (cand %.1f %% of ref)' % (100 * r2), info=True)
    r3 = mc['lap_var_region'] / mr['lap_var_region'] if mr['lap_var_region'] else 0
    add('b.i', 'Laplacian variance, whole region (raw)', True, round(mr['lap_var_region'], 1),
        round(mc['lap_var_region'], 1), 'context (cand %.1f %%)' % (100 * r3), info=True)
    rel = sat_compare(mc['_sat'], mr['_sat'])
    add('c', 'skin saturation at matched luma (weighted rel. diff)', abs(rel) <= THR['sat_rel'], 0.0,
        round(100 * rel, 2), 'within +-3 %% (cand %+.2f %%)' % (100 * rel))
    relm = (mc['skin_sat_mean'] - mr['skin_sat_mean']) / mr['skin_sat_mean'] if mr['skin_sat_mean'] else 0
    add('c.i', 'skin saturation, plain mean', True, round(mr['skin_sat_mean'], 4), round(mc['skin_sat_mean'], 4),
        'context (%+.1f %%; moves with the tan/pale area mix)' % (100 * relm), info=True)
    add('c.i', 'flat-skin grain (luma - median5, std)', True, round(mr['grain'], 2), round(mc['grain'], 2),
        'context (generated texture raises it)', info=True)
    om = outside_mask(cand, ref, mask)
    add('d', 'pixels changed outside the allowed mask', om['outside'] == 0, 0, om['outside'],
        '== 0; changed inside: %d' % om['changed_inside'])
    sm = seams(cand, ref, mask)
    ok = sm['longest_run'] < THR['seam_run'] and sm['n_windows'] == 0
    add('e', 'seams along the mask edge (longest run / windows)', ok, '0 / 0',
        '%d / %d' % (sm['longest_run'], sm['n_windows']),
        'run < %d px and 0 windows (flagged px %d of %d)' % (THR['seam_run'], sm['flagged'], sm['boundary_px']))
    gated = [c for c in checks if c['result'] != 'INFO']
    verdict = 'PASS' if all(c['result'] == 'PASS' for c in gated) else 'FAIL'
    if not quiet:
        print('qgate_chest  candidate: %s' % cand_path)
        print('             reference: %s' % ref_path)
        print('             mask:      %s (region = mask dilated 3 px)' % mask_path)
        for c in checks:
            print('  [%s] %-4s %-55s ref %-10s cand %-10s %s' % (c['result'], c['key'], c['name'], c['ref'], c['cand'], c['rule']))
        for b in om['boxes']:
            print('     outside-mask change box (%d,%d)-(%d,%d) %d px' % (b['x0'], b['y0'], b['x1'], b['y1'], b['px']))
        for b in sm['run_boxes']:
            print('     seam run box (%d,%d)-(%d,%d) run %d' % (b['x0'], b['y0'], b['x1'], b['y1'], b['run']))
        for b in sm['windows'][:6]:
            print('     seam window (%d,%d)-(%d,%d) luma shift %+.1f' % (b['x0'], b['y0'], b['x1'], b['y1'], b['shift']))
        print('VERDICT: %s' % verdict)
    strip = lambda d: {k: v for k, v in d.items() if not k.startswith('_')}  # noqa: E731
    res = dict(candidate=os.path.abspath(cand_path), reference=os.path.abspath(ref_path),
               mask=os.path.abspath(mask_path), thresholds=THR, verdict=verdict, checks=checks, tiles=tl,
               ref_measure=strip(mr), cand_measure=strip(mc), outside_mask=om, seams=sm)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('candidate')
    ap.add_argument('--ref', default=None)
    ap.add_argument('--mask', default=DEF_MASK)
    ap.add_argument('--json', default=None)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    res = run(a.candidate, a.ref, a.mask, a.quiet)
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(res, f, indent=1, default=float)
    sys.exit(0 if res['verdict'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
