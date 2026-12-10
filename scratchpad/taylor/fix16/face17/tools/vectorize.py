#!/usr/bin/env python3
"""vectorize.py - centreline extraction + curve fit of ink lines, with each line's width profile.

Made for v15face's soft grey lines: the fitted width is the INTEGRATED ink coverage across the line, which a
blur does not change, so a line re-rendered crisp at that width keeps v15's weight (see stroke.py).

Usage:
  python vectorize.py IMG --box x0 y0 x1 y1 --out PREFIX [--mask M.png] [--thr 0.35] [--min-len 6]
                      [--smooth 2.0] [--fill-w 10.0] [--close-r 5] [--labels LABELS.png --keep-labels 9,6,7]

Steps:
  1. ink coverage c = (fill - Y) / (fill - ink), fill = grey closing of luma (disc radius --close-r),
  2. line mask = hysteresis threshold of c (--thr strong, --thr-lo weak) inside the box (and --mask),
  3. thick parts (local thickness, i.e. the largest inscribed disc covering the pixel, > 0.7 x --fill-w) are
     FILLS (chin shadow, thick liner wedges): their outline is returned as a sub-pixel polygon (iso-line c = 0.5),
  4. the rest is skeletonised and split into paths between end points and junctions; spurs shorter than
     --min-len that end freely are dropped; paths that continue each other through a junction (turn below
     --merge-angle) are joined into one stroke,
  5. each path is resampled at 1 px, each point is moved along its normal to the coverage centroid of its
     cross-section (sub-pixel centre), positions are smoothed (Gaussian, sigma --smooth px; ends held),
     and a cubic smoothing B-spline is fitted (its knots and coefficients are stored); points whose
     cross-section is not a valley at least --min-depth levels deep on both sides (a step between two fills,
     e.g. a hair shadow edge or an iris colour edge) or whose core is lighter than --max-core (a thin cel-shadow
     stripe in the hair, not ink) are cut off, and mostly-invalid paths are dropped,
     free ends facing each other across a gap <= --bridge px are joined (faint stretches of one stroke),
  6. per point: coverage width (integral of c across the line, px), FWHM of the c profile, core luma,
     core RGB; per line: median 10-90 % edge rise of luma (both sides), as in qgate (a).

Outputs:
  PREFIX_lines.json            lines + fills (format in the 'format' key of the file)
  PREFIX_centrelines4x.png     4x crop: grey image, centrelines coloured by width (blue thin .. red thick),
                               fills outlined in green, ids at line starts
  PREFIX_widths.png            width profile plot of the longest lines
"""
import argparse
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import (bilinear, ink_coverage, jdump, load_mask, load_rgb, luma, normals, resample, trace_paths)

FORMAT = ("lines[i]: id, closed, length (px), ends [deg0, degN] (1 = free end, >2 = junction), "
          "ext [[tl, tr]...] the old line's extent along the normal (px, left/right side ends of the profile), "
          "side_L [[bl, br]...] the fill luma at those ends, "
          "pts [[x,y]...] every 1 px (sub-pixel centres), w [...] coverage width px per point (smoothed), "
          "w_raw [...] unsmoothed, fwhm [...], core_L [...] luma at the core, core_rgb [r,g,b] (darkest 30 %), "
          "rise_med (10-90 % luma rise, px, median of both sides), spline {t, c: [cx, cy], k} (scipy splev). "
          "fills[i]: id, poly [[x,y]...] closed iso-line c = 0.5, area px, mean_L.")


def cross_profiles(c, Y, P, N, half=6.0, step=0.1):
    t = np.arange(-half, half + step / 2, step)
    px = P[:, 0:1] + t[None, :] * N[:, 0:1]
    py = P[:, 1:2] + t[None, :] * N[:, 1:2]
    pc = bilinear(c, px, py)
    pY = bilinear(Y, px, py)
    return t, pc, pY


def walk_side(p, k, d, step, tol=0.6, flat_slope=4.0, flat_frac=0.08, min_slope=20.0):
    """From the core index k walk in direction d while the luma profile keeps rising, past its steepest
    point, until the slope flattens below max(flat_slope levels/px, flat_frac * steepest): that is the
    side's fill level (fix16/defs/tools/deflib.py _walk). The flattening test only starts once the slope has
    reached min_slope levels/px, so the flat core of a wide line is not taken for the fill."""
    T = len(p)
    j = k
    smax = 0.0
    passed = False
    while 0 < j < T - 1:
        dv = p[j + d] - p[j]
        if dv < -tol:
            break
        sl = dv / step
        if sl > smax:
            smax = sl
        elif smax >= min_slope:
            passed = True
        if passed and sl < max(flat_slope, flat_frac * smax):
            break
        j += d
    return j


def measure_line(c, Y, rgb, P, step=0.1, half=6.0, ink_level=12.0, min_depth=30.0, max_core=100.0):
    """Per point: sub-pixel centre offset, coverage width, FWHM, core luma; per line: median edge rise.
    Coverage across the line = (side baseline - Y) / (side baseline - ink), where each side's baseline is
    that side's own fill level (so a line between skin and eye white, or hair and skin, is measured right),
    integrated between the two side ends."""
    N = normals(P)
    t, pc, pY = cross_profiles(c, Y, P, N, half, step)
    c0 = int(round(half / step))
    n = len(P)
    w = np.zeros(n)
    fwhm = np.zeros(n)
    off = np.zeros(n)
    coreL = np.zeros(n)
    rises = []
    valid = np.zeros(n, bool)
    ext = np.zeros((n, 2))
    sideL = np.zeros((n, 2))
    win = int(round(1.5 / step))
    for i in range(n):
        p = pY[i]
        k = c0 - win + int(np.argmin(p[c0 - win:c0 + win + 1]))
        kl = walk_side(p, k, -1, step)
        kr = walk_side(p, k, +1, step)
        bl, br = p[kl], p[kr]
        ext[i] = (t[kl], t[kr])
        sideL[i] = (bl, br)
        # a valley (ink line), not a step between two fills, and dark at the core (not a thin shadow stripe)
        valid[i] = (min(bl, br) - p[k] >= min_depth) and (p[k] <= max_core)
        tt = t[kl:kr + 1]
        base = bl + (br - bl) * (tt - tt[0]) / max(tt[-1] - tt[0], 1e-9)
        cov = np.clip((base - p[kl:kr + 1]) / np.maximum(base - ink_level, 20.0), 0, 1)
        w[i] = float(cov.sum() * step)
        off[i] = float((cov * tt).sum() / max(cov.sum(), 1e-9)) if cov.sum() > 0 else 0.0
        coreL[i] = float(p[k])
        mx = cov.max() if len(cov) else 0
        above = np.nonzero(cov >= 0.5 * mx)[0]
        fwhm[i] = (tt[above[-1]] - tt[above[0]] + step) if len(above) else 0.0
        for side, (a_, b_) in ((-1, (kl, k)), (1, (k, kr))):
            seg = p[a_:b_ + 1] if side > 0 else p[a_:b_ + 1][::-1]
            seg = np.maximum.accumulate(seg)
            C = seg[-1] - seg[0]
            if C < 40:
                continue
            a10 = np.argmax(seg >= seg[0] + 0.1 * C)
            a90 = np.argmax(seg >= seg[0] + 0.9 * C)
            rises.append((a90 - a10) * step)
    # remove junction spikes: running median over 7 points, then cap at 1.6x the line's median
    if n >= 7:
        wm = ndi.median_filter(w, size=7, mode='nearest')
        w = np.minimum(w, np.maximum(wm, 0) * 1.25 + 0.3)
        w = np.minimum(w, 1.6 * np.median(w) + 0.5)
    Pc = P + off[:, None] * N
    measure_line.ext, measure_line.side = ext, sideL
    return Pc, w, fwhm, coreL, (float(np.median(rises)) if rises else float('nan')), valid


def end_dir(P, at_start, k=6):
    P = np.asarray(P, float)
    if at_start:
        a, b = P[0], P[min(k, len(P) - 1)]
    else:
        a, b = P[-1], P[max(len(P) - 1 - k, 0)]
    v = a - b                       # pointing out of the path at that end
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def merge_paths(paths, max_turn=40.0, join_dist=2.5):
    """Join paths that meet at a junction and continue each other (turn < max_turn degrees), greedily
    pairing the straightest continuations, so a stroke crossed by another stroke stays one stroke."""
    paths = [dict(p) for p in paths]
    for p in paths:
        p['path'] = np.asarray(p['path'], float)
    changed = True
    while changed:
        changed = False
        ends = []
        for i, p in enumerate(paths):
            if p.get('closed'):
                continue
            ends.append((i, True, p['path'][0], p['d0']))
            ends.append((i, False, p['path'][-1], p['d1']))
        best = None
        for a in range(len(ends)):
            i, sa, pa, da = ends[a]
            if da <= 2 and da != 0:
                continue                      # free end (1) or interior: only junction ends join
            for b in range(a + 1, len(ends)):
                j, sb, pb, db = ends[b]
                if j == i or db <= 2 and db != 0:
                    continue
                if np.linalg.norm(pa - pb) > join_dist:
                    continue
                va = end_dir(paths[i]['path'], sa)
                vb = end_dir(paths[j]['path'], sb)
                turn = np.degrees(np.arccos(np.clip(-np.dot(va, vb), -1, 1)))
                if turn < max_turn and (best is None or turn < best[0]):
                    best = (turn, i, sa, j, sb)
        if best is not None:
            _, i, sa, j, sb = best
            # orient A so that its joining end is last, B so that its joining end is first
            A = paths[i]['path'][::-1] if sa else paths[i]['path']
            B = paths[j]['path'] if sb else paths[j]['path'][::-1]
            joined = np.vstack([A, B[1:] if np.linalg.norm(A[-1] - B[0]) < 1e-6 else B])
            newp = dict(path=joined, key=None,
                        d0=paths[i]['d1'] if sa else paths[i]['d0'],
                        d1=paths[j]['d1'] if sb else paths[j]['d0'])
            paths = [p for k, p in enumerate(paths) if k not in (i, j)] + [newp]
            changed = True
    return paths


def smooth_path(P, sigma, closed=False):
    if sigma <= 0 or len(P) < 5:
        return P
    mode = 'wrap' if closed else 'nearest'
    Q = np.stack([ndi.gaussian_filter1d(P[:, 0], sigma, mode=mode), ndi.gaussian_filter1d(P[:, 1], sigma, mode=mode)], 1)
    if not closed:
        # hold the ends: blend back to the raw ends over 2 sigma
        n = len(P)
        k = min(int(2 * sigma) + 1, n // 2)
        for i in range(k):
            a = 1 - i / k
            Q[i] = a * P[i] + (1 - a) * Q[i]
            Q[n - 1 - i] = a * P[n - 1 - i] + (1 - a) * Q[n - 1 - i]
    return Q


def fit_spline(P, closed=False):
    if len(P) < 4:
        return None
    try:
        tck, u = splprep([P[:, 0], P[:, 1]], s=len(P) * 0.05, k=3, per=1 if closed else 0, quiet=2)
        return dict(t=tck[0].tolist(), c=[tck[1][0].tolist(), tck[1][1].tolist()], k=int(tck[2]))
    except Exception:
        return None


def vectorize(rgb, box, mask=None, thr=0.35, min_len=6, smooth=2.0, fill_w=10.0, close_r=5, keep=None,
              thr_lo=0.15, merge_angle=40.0, min_depth=30.0, bridge=6.0, max_core=100.0):
    H, W = rgb.shape[:2]
    x0, y0, x1, y1 = box
    c, Y, F = ink_coverage(rgb, r=close_r)
    sel = np.zeros((H, W), bool)
    sel[y0:y1, x0:x1] = True
    if mask is not None:
        sel &= mask
    if keep is not None:
        sel &= keep
    from skimage.filters import apply_hysteresis_threshold
    M = apply_hysteresis_threshold(np.where(sel, c, 0), thr_lo, thr) & sel
    M = ndi.binary_opening(M, np.ones((2, 2))) | (M & (c > 0.6))
    dt = cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5)
    # local thickness: 2 x the radius of the largest inscribed disc covering each pixel (medial-axis discs)
    from skimage.morphology import skeletonize as _sk
    med = _sk(M)
    thick = np.zeros((H, W), np.float32)
    ys, xs = np.nonzero(med & (dt > 1.5))
    order = np.argsort(dt[ys, xs])
    for yy, xx in zip(ys[order], xs[order]):
        r = float(dt[yy, xx])
        cv2.circle(thick, (int(xx), int(yy)), int(round(r)), 2.0 * r, -1)
    fill = M & (thick > 0.7 * fill_w)
    lab, n = ndi.label(fill)
    for i in range(1, n + 1):
        comp = lab == i
        # fills are solid ink: big enough and dark (a wide cel-shadow band in the hair is not a fill)
        if comp.sum() < 30 or np.median(Y[comp]) > 0.6 * max_core:
            fill[comp] = False
    from skimage.morphology import skeletonize
    linemask = M & ~ndi.binary_dilation(fill, iterations=1)
    sk = skeletonize(linemask)
    paths = trace_paths(sk)
    paths = [p for p in paths if not (((p['d0'] == 1) or (p['d1'] == 1)) and
                                      np.linalg.norm(np.diff(p['path'], axis=0), axis=1).sum() < min_len)]
    paths = merge_paths(paths, merge_angle)
    lines = []
    lid = 0
    for p in paths:
        P = p['path']
        closed = bool(p.get('closed', False))
        seglen = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()) if len(P) > 1 else 0.0
        free = (p['d0'] == 1) or (p['d1'] == 1)
        if seglen < min_len and free:
            continue
        if seglen < 2.5:
            continue
        Q, _ = resample(P, 1.0, closed)
        if len(Q) < 3:
            continue
        Pc, w, fwhm, coreL, rise, valid = measure_line(c, Y, rgb, Q, min_depth=min_depth, max_core=max_core)
        # keep the longest run of valley points (closing 3-px gaps); drop lines that are mostly fill steps
        v = ndi.binary_closing(valid, np.ones(5)) | valid
        lab_v, nv = ndi.label(v)
        if nv == 0:
            continue
        runs = [(lab_v == r).sum() for r in range(1, nv + 1)]
        rbest = 1 + int(np.argmax(runs))
        if max(runs) < max(3, 0.5 * len(Q)) and max(runs) < 12:
            continue
        idx = np.nonzero(lab_v == rbest)[0]
        if len(idx) < len(Q):
            closed = False
            d0 = p['d0'] if idx[0] == 0 else 1
            d1 = p['d1'] if idx[-1] == len(Q) - 1 else 1
            p = dict(p, d0=d0, d1=d1)
        Pc, w, fwhm, coreL = Pc[idx], w[idx], fwhm[idx], coreL[idx]
        if len(Pc) < 3:
            continue
        Pc = smooth_path(Pc, smooth, closed)
        Pc, s = resample(Pc, 1.0, closed)
        Pc2, w2, fwhm2, coreL2, rise2, _ = measure_line(c, Y, rgb, Pc, min_depth=min_depth, max_core=max_core)
        ext2, side2 = measure_line.ext, measure_line.side
        # second pass gives the width on the refined centre; positions keep the first pass
        ws = ndi.gaussian_filter1d(w2, 1.5, mode='wrap' if closed else 'nearest')
        ix = np.clip(np.rint(Pc[:, 0]).astype(int), 0, W - 1)
        iy = np.clip(np.rint(Pc[:, 1]).astype(int), 0, H - 1)
        cr = rgb[iy, ix]
        Lc = luma(cr)
        dark = Lc <= np.percentile(Lc, 30)
        lines.append(dict(id='L%03d' % lid, closed=closed, length=float(len(Pc) - (0 if closed else 1)),
                          ends=[int(p['d0']), int(p['d1'])], pts=np.round(Pc, 3), w=np.round(ws, 3),
                          w_raw=np.round(w2, 3), fwhm=np.round(fwhm2, 3), core_L=np.round(coreL2, 1),
                          core_rgb=np.round(np.median(cr[dark], 0), 1), rise_med=round(rise2, 3),
                          ext=np.round(ext2, 2), side_L=np.round(side2, 1),
                          spline=fit_spline(Pc, closed)))
        lid += 1
    if bridge > 0:
        lines = bridge_lines(lines, bridge)
    fills = []
    if fill.any():
        from skimage.measure import find_contours
        lab, n = ndi.label(ndi.binary_dilation(fill, iterations=2))
        for i in range(1, n + 1):
            comp = lab == i
            ys, xs = np.nonzero(comp)
            bx0, by0, bx1, by1 = xs.min() - 5, ys.min() - 5, xs.max() + 6, ys.max() + 6
            near = ndi.binary_dilation(comp, iterations=3)[by0:by1, bx0:bx1]
            sub = np.pad(c[by0:by1, bx0:bx1] * near, 1)
            cs = find_contours(sub, 0.5)
            if not cs:
                continue
            cmax = max(cs, key=len)
            poly = np.stack([cmax[:, 1] + bx0 - 1, cmax[:, 0] + by0 - 1], 1)
            fills.append(dict(id='F%02d' % len(fills), poly=np.round(poly, 3), area=float((sub > 0.5).sum()),
                              mean_L=float(Y[comp & M].mean())))
    return dict(format=FORMAT, box=list(box), params=dict(thr=thr, min_len=min_len, smooth=smooth, fill_w=fill_w,
                                                         close_r=close_r),
                lines=lines, fills=fills), c, M, fill


def bridge_lines(lines, gap=6.0, max_turn=30.0):
    """Join free line ends that face each other across a small gap (a faint stretch of one stroke that fell
    under the thresholds, e.g. a thin hair strand or the thin middle of the mouth line). The gap is filled
    with a straight run whose width is interpolated."""
    L = [dict(l) for l in lines]
    keys = ('pts', 'w', 'w_raw', 'fwhm', 'core_L', 'ext', 'side_L')
    for l in L:
        for k in keys:
            l[k] = np.asarray(l[k], float)
    while True:
        best = None
        for i, a in enumerate(L):
            if a['closed']:
                continue
            for sa in (0, 1):
                if a['ends'][sa] != 1:
                    continue
                pa = a['pts'][0] if sa == 0 else a['pts'][-1]
                va = end_dir(a['pts'], sa == 0)
                for j, b in enumerate(L):
                    if j == i or b['closed']:
                        continue
                    for sb in (0, 1):
                        if b['ends'][sb] != 1:
                            continue
                        pb = b['pts'][0] if sb == 0 else b['pts'][-1]
                        d = np.linalg.norm(pb - pa)
                        if d > gap or d < 1e-6:
                            continue
                        vb = end_dir(b['pts'], sb == 0)
                        u = (pb - pa) / d
                        t1 = np.degrees(np.arccos(np.clip(np.dot(va, u), -1, 1)))
                        t2 = np.degrees(np.arccos(np.clip(np.dot(vb, -u), -1, 1)))
                        if max(t1, t2) < max_turn and (best is None or d < best[0]):
                            best = (d, i, sa, j, sb)
        if best is None:
            break
        d, i, sa, j, sb = best
        a, b = L[i], L[j]
        def rev(v, k):
            v = v[::-1]
            if k == 'ext':
                return -v[:, ::-1]          # reversed direction flips the normal: left/right swap
            if k == 'side_L':
                return v[:, ::-1]
            return v
        A = rev(a['pts'], 'pts') if sa == 0 else a['pts']           # a's joining end last
        B = b['pts'] if sb == 0 else rev(b['pts'], 'pts')           # b's joining end first
        n = max(int(np.ceil(d)), 1)
        tt = np.linspace(0, 1, n + 1)[1:-1]
        G = A[-1] + (B[0] - A[-1]) * tt[:, None]
        new = dict(a)
        new['pts'] = np.vstack([A, G, B])
        for k in keys[1:]:
            va_ = rev(a[k], k) if sa == 0 else a[k]
            vb_ = b[k] if sb == 0 else rev(b[k], k)
            if va_.ndim == 2:
                new[k] = np.vstack([va_, va_[-1] + (vb_[0] - va_[-1]) * tt[:, None], vb_])
            else:
                new[k] = np.concatenate([va_, va_[-1] + (vb_[0] - va_[-1]) * tt, vb_])
        new['ends'] = [a['ends'][1 - sa], b['ends'][1 - sb]]
        new['length'] = float(len(new['pts']) - 1)
        new['spline'] = fit_spline(new['pts'])
        new['bridged'] = a.get('bridged', 0) + b.get('bridged', 0) + 1
        L = [l for k, l in enumerate(L) if k not in (i, j)] + [new]
    for k, l in enumerate(sorted(L, key=lambda l: (l['pts'][:, 1].min(), l['pts'][:, 0].min()))):
        l['id'] = 'L%03d' % k
    return sorted(L, key=lambda l: l['id'])


def width_colour(w, wmax=6.0):
    t = float(np.clip(w / wmax, 0, 1))
    return (int(255 * t), int(80 + 100 * (1 - abs(t - 0.5) * 2)), int(255 * (1 - t)))


def debug_png(rgb, res, box, path, sc=4):
    x0, y0, x1, y1 = box
    sub = rgb[y0:y1, x0:x1]
    g = luma(sub)
    base = np.stack([g * 0.55 + 110] * 3, -1)
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 10)
    except Exception:
        f = ImageFont.load_default()
    for fl in res['fills']:
        P = (np.asarray(fl['poly']) - [x0, y0] + 0.5) * sc
        d.line([tuple(p) for p in P] + [tuple(P[0])], fill=(0, 200, 0), width=2)
    for ln in res['lines']:
        P = (np.asarray(ln['pts']) - [x0, y0] + 0.5) * sc
        w = np.asarray(ln['w'])
        for i in range(len(P) - 1):
            d.line([tuple(P[i]), tuple(P[i + 1])], fill=width_colour(w[i]), width=2)
        if ln['length'] >= 15:
            d.text(tuple(P[0] + 2), ln['id'], fill=(0, 0, 0), font=f)
    im.save(path)


def widths_png(res, path, n=8):
    L = sorted(res['lines'], key=lambda l: -l['length'])[:n]
    Wd, Hh = 900, 60 * len(L) + 20
    im = Image.new('RGB', (Wd, Hh), 'white')
    d = ImageDraw.Draw(im)
    for k, ln in enumerate(L):
        w = np.asarray(ln['w'])
        wr = np.asarray(ln['w_raw'])
        y0 = 20 + 60 * k + 50
        xs = np.linspace(40, Wd - 20, len(w))
        d.text((2, y0 - 45), ln['id'], fill='black')
        d.line([(40, y0), (Wd - 20, y0)], fill=(200, 200, 200))
        d.line(list(zip(xs, y0 - wr * 7)), fill=(200, 160, 160))
        d.line(list(zip(xs, y0 - w * 7)), fill=(200, 0, 0), width=2)
        d.text((Wd - 140, y0 - 45), 'med %.2f max %.2f px' % (np.median(w), w.max()), fill='black')
    im.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image')
    ap.add_argument('--box', nargs=4, type=int, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--mask')
    ap.add_argument('--labels', help='label PNG from regionmap.py; with --keep-labels only those labels are vectorised')
    ap.add_argument('--keep-labels', default=None)
    ap.add_argument('--thr', type=float, default=0.35, help='strong coverage threshold (hysteresis high)')
    ap.add_argument('--thr-lo', type=float, default=0.15, help='weak coverage threshold (hysteresis low)')
    ap.add_argument('--merge-angle', type=float, default=40.0, help='join paths through junctions below this turn')
    ap.add_argument('--bridge', type=float, default=6.0, help='join free ends facing each other across <= this gap')
    ap.add_argument('--max-core', type=float, default=100.0,
                    help='a line point must have core luma <= this (ink), else it is a thin shadow stripe')
    ap.add_argument('--min-depth', type=float, default=30.0,
                    help='a line point must be at least this many luma levels darker than BOTH sides (valley test)')
    ap.add_argument('--min-len', type=float, default=6)
    ap.add_argument('--smooth', type=float, default=2.0)
    ap.add_argument('--fill-w', type=float, default=10.0)
    ap.add_argument('--close-r', type=int, default=5)
    a = ap.parse_args()
    rgb = load_rgb(a.image)
    mask = load_mask(a.mask, rgb.shape) if a.mask else None
    keep = None
    if a.labels and a.keep_labels:
        lab = np.asarray(Image.open(a.labels))
        ks = [int(v) for v in a.keep_labels.split(',')]
        keep = ndi.binary_dilation(np.isin(lab, ks), iterations=1)
    res, c, M, fill = vectorize(rgb, a.box, mask, a.thr, a.min_len, a.smooth, a.fill_w, a.close_r, keep,
                                a.thr_lo, a.merge_angle, a.min_depth, a.bridge, a.max_core)
    res['image'] = os.path.abspath(a.image)
    jdump(a.out + '_lines.json', res)
    debug_png(rgb, res, a.box, a.out + '_centrelines4x.png')
    widths_png(res, a.out + '_widths.png')
    ws = np.concatenate([np.asarray(l['w']) for l in res['lines']]) if res['lines'] else np.zeros(1)
    print('%d lines, %d fills; coverage width median %.2f px, p90 %.2f; total length %.0f px' % (
        len(res['lines']), len(res['fills']), np.median(ws), np.percentile(ws, 90),
        sum(l['length'] for l in res['lines'])))


if __name__ == '__main__':
    main()
