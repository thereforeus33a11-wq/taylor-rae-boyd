#!/usr/bin/env python3
"""stroke.py - crisp re-inking of vectorised lines with v14's measured ink profile.

Takes the lines JSON from vectorize.py (soft v15 lines -> centreline + coverage width) and renders each line as a
supersampled variable-width brush stroke (union of discs, ss x ss sub-pixels, box filter) with a small Gaussian
edge spread chosen so that the 10-90 % rise of the ink edge equals v14's (--edge-sigma, calibrated with
--calibrate). The old soft line is erased first, inside a footprint next to the new ink only: it is un-composited
(under = (pixel - ink * a) / (1 - a), a = old coverage), and its core takes the nearest un-composited value, so the
soft grey halo does not survive next to the new line (DECISIONS U: v15's soft pixels must not survive where a line
is) and the real fill beside it (highlights, shadow edges) is kept.

Usage:
  python stroke.py --base IMG --lines LINES.json --out PREFIX [--ids L001,L004 | --min-length 4]
                   [--ink 6,4,4 | --ink line] [--edge-sigma 0.30] [--width-scale 1.0] [--width-add 0]
                   [--min-width 0.6] [--taper 3] [--no-erase] [--protect MASK.png] [--ss 4] [--fills]
                   [--cut ID:s0:s1 ...] [--cut-taper 1.5] [--line-scale ID:k ...] [--erase uncomposite|interp]
  python stroke.py --calibrate [--ref V14.png --ref-box x0 y0 x1 y1]   -> prints the edge sigma that matches v14

Width: the coverage width measured by vectorize.py is the integral of ink coverage across the line, which a blur
keeps, so rendering at that width keeps the line's weight while the edge becomes crisp. --width-scale and
--width-add adjust it (e.g. thinner brows, DECISIONS V3). --taper px forces a taper to --min-width over the last
px at free ends (ends with degree 1). --cut ID:s0:s1 leaves an arc-length interval of a line un-inked and erases the
old line there (the brow notch of DECISIONS V2: e.g. --cut L003:-14:-11 opens a 3 px slit 11 px from the line's
end); --line-scale ID:k scales one line's width.

Outputs: PREFIX_result.png, PREFIX_ink.png (RGBA: ink colour, coverage alpha), PREFIX_change.png,
         PREFIX_ba3x.png (before / after / v14 reference crop if --ref-show given)
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import (V14, V14_INK, ink_coverage, jload, load_mask, load_rgb, luma, polygon_coverage, resample,
                    save_mask, save_rgb, stroke_coverage)

# calibrated with --calibrate against v14 clothed (face box), see GAP.md
DEFAULT_EDGE_SIGMA = 0.35


def dense(pts, w, step=0.1):
    P = np.asarray(pts, float)
    w = np.asarray(w, float)
    if len(P) < 2:
        return P, w
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(int(np.ceil(s[-1] / step)) + 1, 2)
    ss = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(ss, s, P[:, 0]), np.interp(ss, s, P[:, 1])], 1)
    return Q, np.interp(ss, s, w)


def shaped_width(ln, a):
    w = np.asarray(ln['w'], float) * a.width_scale + a.width_add
    w = np.maximum(w, a.min_width)
    n = len(w)
    if a.taper > 0 and n > 4:
        k = int(min(a.taper, n // 3))
        ramp = np.linspace(0, 1, k + 1)[:-1]
        if ln['ends'][0] == 1:
            w[:k] = np.minimum(w[:k], a.min_width + (w[k] - a.min_width) * ramp)
        if ln['ends'][1] == 1:
            w[n - k:] = np.minimum(w[n - k:], a.min_width + (w[n - k - 1] - a.min_width) * ramp[::-1])
    return w


def erase_soft_lines(base, footprint, basemap, oldcol, a_max=0.6):
    """Remove the old soft line inside its footprint by un-compositing it with ITS OWN colour (oldcol, the line's
    measured core RGB): pixel = under * (1 - a) + oldcol * a, with a = (baseline - Y) / (baseline - Y_core), where
    the baseline is the line's own side fill level from vectorize.py (side_L, interpolated across the line). So
    under = (pixel - oldcol * a) / (1 - a). This keeps the real local fill next to the line (highlights, thin
    shadow stripes) instead of copying neighbours. Where a > a_max (the old core) the division is unstable: those
    pixels take the nearest un-composited value (they lie under the new line)."""
    if not footprint.any():
        return base.copy()
    Y = luma(base)
    Yc = luma(oldcol)
    a = np.clip((basemap - Y) / np.maximum(basemap - Yc, 15.0), 0, 0.98)
    a3 = a[..., None]
    under = np.clip((base - oldcol * a3) / (1 - a3), 0, 255)
    ok = (a <= a_max) | ~footprint
    _, (iy, ix) = ndi.distance_transform_edt(~ok, return_indices=True)
    fixed = under[iy, ix]
    out = base.copy()
    out[footprint] = np.where(ok[footprint][:, None], under[footprint], fixed[footprint])
    return out


def old_footprint(ln, shape, step=0.25):
    """Pixels inside the old line's measured extent (ext) and the baseline luma there (from side_L)."""
    from f17lib import normals
    H, W = shape[:2]
    P = np.asarray(ln['pts'], float)
    N = normals(P, ln.get('closed', False))
    E = np.asarray(ln.get('ext', [[-2, 2]] * len(P)), float)
    S = np.asarray(ln.get('side_L', [[200, 200]] * len(P)), float)
    xs, ys, vs = [], [], []
    for i in range(len(P)):
        tl, tr = E[i]
        tl, tr = min(tl, -0.5), max(tr, 0.5)
        tt = np.arange(tl, tr + step / 2, step)
        f = (tt - tl) / max(tr - tl, 1e-6)
        xs.append(P[i, 0] + tt * N[i, 0])
        ys.append(P[i, 1] + tt * N[i, 1])
        vs.append(S[i, 0] + (S[i, 1] - S[i, 0]) * f)
    xs = np.rint(np.concatenate(xs)).astype(int)
    ys = np.rint(np.concatenate(ys)).astype(int)
    vs = np.concatenate(vs)
    ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    return xs[ok], ys[ok], vs[ok]


def interp_footprint(ln, base, step=0.25, pad=1.0, grow=1.0):
    """Old line footprint (its measured extent ext, grown by `grow` px each side) with a fill colour per pixel
    linearly interpolated ACROSS the line between the real side colours just outside it (sampled `pad` px beyond
    the extent, median-smoothed along the line). For thick soft features being thinned (brows): no
    un-compositing, so the skin under the old core is rebuilt from both sides (lid shade below, forehead above)."""
    from f17lib import bilinear, normals
    H, W = base.shape[:2]
    P = np.asarray(ln['pts'], float)
    N = normals(P, ln.get('closed', False))
    E = np.asarray(ln.get('ext', [[-2, 2]] * len(P)), float)
    tl = np.minimum(E[:, 0], -0.5) - grow
    tr = np.maximum(E[:, 1], 0.5) + grow
    cl = bilinear(base, P[:, 0] + (tl - pad) * N[:, 0], P[:, 1] + (tl - pad) * N[:, 1])
    cr = bilinear(base, P[:, 0] + (tr + pad) * N[:, 0], P[:, 1] + (tr + pad) * N[:, 1])
    k = min(5, len(P) // 2 * 2 + 1 if len(P) < 5 else 5)
    if k >= 3:
        cl = ndi.median_filter(cl, size=(k, 1), mode='nearest')
        cr = ndi.median_filter(cr, size=(k, 1), mode='nearest')
    xs, ys, cs = [], [], []
    for i in range(len(P)):
        tt = np.arange(tl[i], tr[i] + step / 2, step)
        f = ((tt - tl[i]) / max(tr[i] - tl[i], 1e-6))[:, None]
        xs.append(P[i, 0] + tt * N[i, 0])
        ys.append(P[i, 1] + tt * N[i, 1])
        cs.append(cl[i] * (1 - f) + cr[i] * f)
    xs = np.rint(np.concatenate(xs)).astype(int)
    ys = np.rint(np.concatenate(ys)).astype(int)
    cs = np.concatenate(cs)
    ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    return xs[ok], ys[ok], cs[ok]


def render(base, lines, a, fills=()):
    H, W = base.shape[:2]
    cov_old, Y, F = ink_coverage(base, r=5)
    total = np.zeros((H, W), np.float32)
    foot = np.zeros((H, W), bool)
    foot_cut = np.zeros((H, W), bool)
    icol = np.zeros((H, W, 3), np.float64)
    iwt = np.zeros((H, W), np.float64)

    def add_interp(l):
        gx, gy, gc = interp_footprint(l, base)
        np.add.at(icol, (gy, gx), gc)
        np.add.at(iwt, (gy, gx), 1.0)
        m = np.zeros((H, W), bool)
        m[gy, gx] = True
        return m
    oldcol = np.zeros((H, W, 3), np.float64) + np.asarray(V14_INK)
    basemap = np.zeros((H, W), np.float64)
    inkcol = np.zeros((H, W, 3), np.float32)
    for ln in lines:
        P = np.asarray(ln['pts'], float)
        if len(P) < 2:
            continue
        w = shaped_width(ln, a) * a.line_scale.get(ln['id'], 1.0)
        w = np.maximum(w, a.min_width)
        # cuts (e.g. the brow notch, DECISIONS V2): arc-length intervals where no ink is drawn and the old line
        # is always erased; the cut ends get a short taper (--cut-taper px)
        sarc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        keep = np.ones(len(P), bool)
        for (c0, c1) in a.cuts.get(ln['id'], []):
            c0 = c0 + sarc[-1] if c0 < 0 else c0
            c1 = c1 + sarc[-1] if c1 < 0 else c1
            cutm = (sarc >= min(c0, c1)) & (sarc <= max(c0, c1))
            keep &= ~cutm
            if cutm.any():
                sub = dict(ln, pts=P[cutm].tolist())
                for k in ('ext', 'side_L'):
                    if k in ln:
                        sub[k] = np.asarray(ln[k])[cutm].tolist()
                foot_cut |= add_interp(sub)
        segs = []
        if keep.all():
            segs = [(np.arange(len(P)), False, False)]
        else:
            lab_, n_ = ndi.label(keep)
            for j in range(1, n_ + 1):
                idx = np.nonzero(lab_ == j)[0]
                if len(idx) >= 2:
                    segs.append((idx, idx[0] > 0, idx[-1] < len(P) - 1))
        cov = np.zeros((H, W), np.float32)
        bb = None
        for idx, cut_start, cut_end in segs:
            ws = w[idx].copy()
            if a.cut_taper > 0:
                k = int(min(a.cut_taper, max(len(ws) // 3, 1)))
                ramp = np.linspace(0.45, 1, k + 1)[:-1]
                if cut_start:
                    ws[:k] = ws[:k] * ramp
                if cut_end:
                    ws[len(ws) - k:] = ws[len(ws) - k:] * ramp[::-1]
            C, wd = dense(P[idx], ws)
            if ln.get('closed') and keep.all():
                C = np.vstack([C, C[:1]])
                wd = np.concatenate([wd, wd[:1]])
            cs, bs = stroke_coverage(C, wd, (H, W), ss=a.ss, edge_sigma=a.edge_sigma)
            if bs is None:
                continue
            cov = np.maximum(cov, cs)
            bb = bs
        if bb is None and not a.cuts.get(ln['id']):
            continue
        # footprint of the OLD soft line: its measured extent across the line (vectorize.py ext), with the
        # baseline fill luma there (side_L); where lines overlap, the brighter baseline wins
        if a.erase == 'interp':
            foot |= add_interp(ln)
        fx, fy, fv = old_footprint(ln, (H, W))
        upd_o = fv > basemap[fy, fx]
        basemap[fy[upd_o], fx[upd_o]] = fv[upd_o]
        oldcol[fy, fx] = np.asarray(ln['core_rgb'], float)
        foot[fy, fx] = True
        if a.ink == 'line':
            col = np.asarray(ln['core_rgb'], np.float32)
        else:
            col = np.asarray(a.ink_rgb, np.float32)
        # union of coverages (max), colour of the strongest
        upd = cov > total
        inkcol[upd] = col
        total = np.maximum(total, cov)
    for fl in fills:
        cov = polygon_coverage(fl['poly'], (H, W), ss=a.ss, edge_sigma=a.edge_sigma)
        Po = np.asarray(fl['poly'], float)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.rint(Po).astype(np.int32)], 1)
        fpf = ndi.binary_dilation(m > 0, iterations=2) & (cov_old > 0.03)
        foot |= fpf
        basemap[fpf] = np.maximum(basemap[fpf], F[fpf])
        upd = cov > total
        inkcol[upd] = np.asarray(a.ink_rgb if a.ink != 'line' else V14_INK, np.float32)
        total = np.maximum(total, cov)
    # only erase old soft ink next to new ink (never leave a hole where nothing new is drawn)
    foot &= ndi.binary_dilation(total > 0.02, iterations=2)
    foot |= foot_cut
    if a.protect is not None:
        foot &= ~a.protect
        total[a.protect] = 0
    basemap = np.where(basemap > 0, basemap, F)
    under = erase_soft_lines(base, foot, basemap, oldcol) if not a.no_erase else base.copy()
    if not a.no_erase:
        hasi = (iwt > 0) & (foot | foot_cut)
        under[hasi] = icol[hasi] / iwt[hasi][:, None]
    t = total[..., None].astype(np.float64)
    out = under * (1 - t) + inkcol.astype(np.float64) * t
    out = np.where((foot | (total > 0))[..., None], out, base)
    return out, total, inkcol, foot


def calibrate(ref_path, box):
    """Find the edge sigma whose rendered strokes measure like v14's ink in qgate (a)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import qgate
    ref = load_rgb(ref_path)
    wr, lr, _ = qgate.ink_edges(ref, box=tuple(box), exclude_wedge=False)
    target_med, target_p75 = float(np.median(wr)), float(np.percentile(wr, 75))
    # synthetic: strokes of widths 1.5-6 px in random directions on skin colour
    rng = np.random.default_rng(3)
    H, W = 260, 260
    skin = np.array([217.0, 142.0, 118.0])
    lines = []
    for k in range(40):
        p0 = rng.uniform(20, 240, 2)
        ang = rng.uniform(0, np.pi)
        L = rng.uniform(25, 60)
        t = np.linspace(0, L, int(L) + 1)
        bend = rng.uniform(-0.01, 0.01)
        P = np.stack([p0[0] + t * np.cos(ang) + bend * t * t * np.sin(ang),
                      p0[1] + t * np.sin(ang) - bend * t * t * np.cos(ang)], 1)
        lines.append((P, rng.uniform(1.5, 6.0)))
    rows = []
    for sg in (0.0, 0.15, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60):
        img = np.tile(skin, (H, W, 1))
        tot = np.zeros((H, W), np.float32)
        for P, w in lines:
            C, wd = dense(P, np.full(len(P), w))
            cov, _ = stroke_coverage(C, wd, (H, W), ss=4, edge_sigma=sg)
            tot = np.maximum(tot, cov)
        img = img * (1 - tot[..., None]) + np.array(V14_INK) * tot[..., None]
        img = np.clip(np.rint(img), 0, 255)
        ws, ls, _ = qgate.ink_edges(img, box=(10, 10, W - 10, H - 10), exclude_wedge=False)
        rows.append((sg, float(np.median(ws)), float(np.percentile(ws, 75))))
    print('v14 target (%s, box %s): median %.3f  p75 %.3f' % (os.path.basename(ref_path), box, target_med, target_p75))
    for sg, m, p in rows:
        print('  edge_sigma %.2f: median %.3f  p75 %.3f' % (sg, m, p))
    best = min(rows, key=lambda r: abs(r[1] - target_med) + 0.5 * abs(r[2] - target_p75))
    print('best edge_sigma: %.2f' % best[0])
    return best[0], rows, (target_med, target_p75)


def ba_sheet(before, after, box, path, ref=None, sc=3):
    x0, y0, x1, y1 = box
    tiles = [before[y0:y1, x0:x1], after[y0:y1, x0:x1]]
    if ref is not None:
        tiles.append(ref[y0:y1, x0:x1])
    ims = [Image.fromarray(np.clip(np.rint(t), 0, 255).astype(np.uint8)).resize(((x1 - x0) * sc, (y1 - y0) * sc),
                                                                                 Image.NEAREST) for t in tiles]
    S = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), ims[0].height), 'white')
    x = 0
    for i in ims:
        S.paste(i, (x, 0))
        x += i.width + 8
    S.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base')
    ap.add_argument('--lines')
    ap.add_argument('--out')
    ap.add_argument('--ids', default=None)
    ap.add_argument('--min-length', type=float, default=4.0)
    ap.add_argument('--ink', default='%d,%d,%d' % tuple(int(v) for v in V14_INK))
    ap.add_argument('--edge-sigma', type=float, default=DEFAULT_EDGE_SIGMA)
    ap.add_argument('--width-scale', type=float, default=1.0)
    ap.add_argument('--width-add', type=float, default=0.0)
    ap.add_argument('--min-width', type=float, default=0.6)
    ap.add_argument('--taper', type=float, default=0.0)
    ap.add_argument('--no-erase', action='store_true')
    ap.add_argument('--protect', default=None)
    ap.add_argument('--ss', type=int, default=4)
    ap.add_argument('--fills', action='store_true', help='also render the fill polygons')
    ap.add_argument('--sheet-box', nargs=4, type=int, default=None)
    ap.add_argument('--ref-show', default=None, help='image to show as the third tile of the 3x sheet (e.g. v14)')
    ap.add_argument('--cut', action='append', default=[],
                    help='ID:s0:s1 arc-length interval (px from the line start; negative = from the end) left '
                         'un-inked and erased, e.g. the brow notch; repeatable')
    ap.add_argument('--erase', choices=['uncomposite', 'interp'], default='uncomposite',
                    help='uncomposite (default, thin lines on textured fills) or interp (thick soft features being '
                         'thinned, e.g. brows: refill across the line from both side colours); cuts always use interp')
    ap.add_argument('--cut-taper', type=float, default=1.5, help='taper (px) of the stroke ends at a cut')
    ap.add_argument('--line-scale', action='append', default=[], help='ID:k width factor for one line; repeatable')
    ap.add_argument('--calibrate', action='store_true')
    ap.add_argument('--ref', default=V14['clothed'])
    ap.add_argument('--ref-box', nargs=4, type=int, default=[682, 207, 919, 433])
    a = ap.parse_args()
    if a.calibrate:
        calibrate(a.ref, a.ref_box)
        return
    base = load_rgb(a.base)
    J = jload(a.lines)
    lines = J['lines']
    if a.ids:
        ids = set(a.ids.split(','))
        lines = [l for l in lines if l['id'] in ids]
    else:
        lines = [l for l in lines if l['length'] >= a.min_length]
    a.ink_rgb = [float(v) for v in a.ink.split(',')] if a.ink != 'line' else None
    cuts = {}
    for c in a.cut:
        i, s0, s1 = c.split(':')
        cuts.setdefault(i, []).append((float(s0), float(s1)))
    a.cuts = cuts
    a.line_scale = {c.split(':')[0]: float(c.split(':')[1]) for c in a.line_scale}
    a.protect = load_mask(a.protect, base.shape) if a.protect else None
    out, total, inkcol, foot = render(base, lines, a, J['fills'] if a.fills else ())
    save_rgb(a.out + '_result.png', out)
    rgba = np.concatenate([inkcol, total[..., None] * 255], -1)
    Image.fromarray(np.clip(np.rint(rgba), 0, 255).astype(np.uint8), 'RGBA').save(a.out + '_ink.png')
    ch = np.abs(np.rint(out) - base).max(-1) > 0
    save_mask(a.out + '_change.png', ch)
    box = a.sheet_box or J['box']
    ref = load_rgb(a.ref_show) if a.ref_show else None
    ba_sheet(base, out, box, a.out + '_ba3x.png', ref)
    print('rendered %d lines; changed %d px; footprint %d px' % (len(lines), int(ch.sum()), int(foot.sum())))


if __name__ == '__main__':
    main()
