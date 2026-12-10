#!/usr/bin/env python3
"""reink.py: re-ink one contour of a base image as a fitted, supersampled vector brush line.

Edge mode (silhouette lines, default): the OUTER edge of the existing black line is extracted (luma iso-line,
subpixel), smoothed (robust curvature-aware penalised spline, real corners kept where marked), optionally
reshaped (guides / nudges / pushes), the original width profile is measured and smoothed into a natural brush
profile, and the new black line plus the blue-grey rim band INSIDE it are rendered at 4x and area-downsampled.
Pixels the old line / band / halo / smudge covered but the new line does not are refilled: the background side
from the background gradient model (with the base's own grain), the inside from the neighbouring original
colours extended along the contour normal (no blur).

Center mode (internal strokes: finger / toe separations, limb overlaps, hair strands, clothing edges): the
stroke's skeleton is the reference curve, the width is symmetric, both sides are refilled from their own side.

Selection (one contour per call; chain calls for more):
  --box x0 y0 x1 y1 [--pick x,y]      the edge chain inside the box (nearest to --pick, else the longest)
  --poly "x,y;x,y;..." [--pick x,y]   same with a polygon
  --contours contours.json --contour-id S3 [--range i0 i1]   a chain from silhouette.py
  --from-json curves.json             re-render an (edited) curves file from an earlier run

Shape controls (P4, small local reshapes only):
  --corner x,y          keep a real corner (between toes / fingers, armpit, crotch, strand end); repeatable
  --guide "x,y;x,y;.."  replace the curve between the guide's two ends by this polyline (then smoothed); repeatable
  --nudge x,y,dx,dy,r   move the curve near (x,y) by (dx,dy), raised-cosine falloff over radius r; repeatable
  --push x,y,d,r        move the curve near (x,y) along its OUTWARD normal by d px (negative = inward); repeatable

Line controls:
  --smooth Lc (px, default 28)   position smoothing cutoff wavelength; larger = smoother; 14-20 for toes/fingers
  --robust c (px, default 0.8)   notch/bump rejection threshold (0 = off)
  --width-smooth Lw (default 70) --width-scale k --width-target px --width-min px --width-max px
  --curve-weight k (default 0.10)  heavier line under convex curves
  --taper-start px --taper-end px --taper-at x,y,len --tip px (default 0.6)
  --band auto|on|off|full  --band-width px  --band-color r,g,b  --ink-color r,g,b
  --protect mask.png (repeatable; pixels there are never changed)
  --mode edge|center (default: edge; a --pick on a thin internal stroke may suggest center)

Cut ends (where the re-inked part meets untouched line):
  --ramp px (default 12)        position blends back to the original curve over this arc length
  --width-ramp px (default 24)  width and band blend back to the original; automatically longer when the change is
                                big (8 px per px of band change, 16 px per px of width change)
  --xfade px (default 10)       texture crossfade of band / fill pixels (never ink) so old band streaks fade out
  --sharpen k (default 1.0)     ink edge AA steepness; 1.0 = exact 4x box coverage (best: >1.1 adds stair-steps)
  --ss n (default 4)  supersampling   --accumulate CHANGE.png  OR an earlier change mask into this one   --dry

Editing a curves JSON (--from-json): change the numbers in 'ctrl' rows [x, y, width, band, corner, valid]
(one row every 4 px of curve, 'ctrl_index' says which curve sample each row is). Unedited rows reproduce the
stored render exactly; edited x / y / width / band are applied as a smooth (natural cubic) delta between rows,
a changed valid flag switches the curve on / off half-way to the neighbouring rows. If rows are added or removed
or corner flags change, the dense curve is rebuilt from the rows (cubic spline per corner-free piece).

Outputs in --out DIR with --name NAME:
  NAME_result.png   composite      NAME_change.png   changed pixels (white)
  NAME_curves.json  curve + width + band + fill data (edit 'ctrl' and re-render with --from-json)
  NAME_debug4x.png  old edge (red), new curve (green), control points, start (green dot) / end (red dot)
  NAME_ba3x.png     before / after / change at 3x
"""
import argparse
import os
import sys

import cv2
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import (LUMA, background_model, bg_fill, bilinear, chroma, crop_up, curvature, die, gsmooth1d, ink_masks,
                    is_bandlike, labelled_row, lam_for_cutoff, load_json, load_mask, load_rgb, luma, parse_box,
                    parse_points, poly_mask, resample_polyline, save_json, save_mask, save_rgb, stack_rows, to_u8,
                    whittaker)
from silhouette import EDGE_LEVEL, edge_chains, skeleton_branches

VERSION = 1


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def parse_floats(s, n=None):
    v = [float(t) for t in s.replace(";", ",").split(",") if t.strip()]
    if n is not None and len(v) != n:
        raise ValueError(f"expected {n} numbers in '{s}'")
    return v


# ============================================================================ selection
def selection_mask(shape, a):
    H, W = shape[:2]
    pick = np.array(parse_floats(a.pick, 2)) if a.pick else None
    if getattr(a, "trace", None):
        P = np.array(parse_points(a.trace), float)
        im = np.zeros((H, W), np.uint8)
        cv2.polylines(im, [np.rint(P).astype(np.int32).reshape(-1, 1, 2)], False, 255, thickness=13)
        return im > 0, P[len(P) // 2], "edge"
    if a.box:
        x0, y0, x1, y1 = a.box
        m = np.zeros((H, W), bool)
        m[max(0, int(np.floor(y0))):min(H, int(np.ceil(y1))), max(0, int(np.floor(x0))):min(W, int(np.ceil(x1)))] = True
        return m, pick, None
    if a.poly:
        return poly_mask(shape, parse_points(a.poly)), pick, None
    if a.contour_id:
        if not a.contours:
            die("--contour-id needs --contours")
        J = load_json(a.contours)
        it = next((c for c in J["contours"] if c["id"] == a.contour_id), None)
        if it is None:
            die(f"contour {a.contour_id} not in {a.contours}")
        P = np.array(it["pts"], float)
        if a.range:
            i0, i1 = [int(v) for v in a.range]
            P = P[i0:i1 + 1]
        im = np.zeros((H, W), np.uint8)
        cv2.polylines(im, [np.rint(P).astype(np.int32).reshape(-1, 1, 2)], False, 255, thickness=13)
        if pick is None:
            pick = P[len(P) // 2]
        mode = "center" if it["type"] == "internal_stroke" else "edge"
        return im > 0, pick, mode
    die("give a selection: --box, --poly, --contour-id or --from-json")


# ============================================================================ chain extraction
def orient_chain(P, ref_pts, ref_out, closed):
    """Resampled chain P; outward normals from the nearest original vertices (majority sign)."""
    d = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    nl = np.column_stack([-t[:, 1], t[:, 0]])
    _, k = cKDTree(ref_pts).query(P)
    s = np.sign((nl * ref_out[k]).sum(1).sum())
    return nl * (s if s != 0 else 1.0)


OUTER_ANY = {"dir": None}


def internal_edge_chains(img, roi, outdir, level=EDGE_LEVEL, min_len=8):
    """Front patch: edges of black strokes whatever lies outside (hair, arm, cloth): the luma iso-line on the side
    of the stroke whose outward normal points along `outdir`."""
    from skimage import measure as _measure
    H, W, _ = img.shape
    x0, y0, x1, y1 = [int(round(v)) for v in roi]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    Lf = luma(img)
    conts = _measure.find_contours(Lf[y0:y1, x0:x1].astype(np.float64), level)
    od = np.asarray(outdir, float)
    od = od / max(np.hypot(*od), 1e-9)
    chains = []
    for c in conts:
        if len(c) < min_len:
            continue
        P = np.column_stack([c[:, 1] + x0, c[:, 0] + y0])
        closed = np.hypot(*(P[0] - P[-1])) < 1e-6
        if closed:
            P = P[:-1]
        d = np.gradient(P, axis=0) if not closed else (np.roll(P, -1, 0) - np.roll(P, 1, 0))
        t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
        n = np.column_stack([-t[:, 1], t[:, 0]])
        Lp = bilinear(Lf, P[:, 0] + n[:, 0] * 1.2, P[:, 1] + n[:, 1] * 1.2)
        Lm = bilinear(Lf, P[:, 0] - n[:, 0] * 1.2, P[:, 1] - n[:, 1] * 1.2)
        sgn = np.sign(Lp - Lm)
        sgn = np.sign(ndi.uniform_filter1d(sgn, 9, mode="wrap" if closed else "nearest") + 1e-3)
        nb = n * sgn[:, None]
        o = (nb @ od) > 0.2
        o = ndi.binary_closing(o, structure=np.ones(5)) & ndi.binary_dilation(o, structure=np.ones(5)) if len(o) > 5 else o
        idx = np.nonzero(o)[0]
        if len(idx) == 0:
            continue
        runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        if closed and len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(P) - 1:
            runs[0] = np.concatenate([runs[-1], runs[0]])
            runs = runs[:-1]
        for r in runs:
            if len(r) >= min_len:
                chains.append(dict(pts=P[r], out=nb[r], closed=False))
    return chains


def extract_edge_chain(img, bgm, sel, pick, margin=44):
    ys, xs = np.nonzero(sel)
    roi = (xs.min() - margin, ys.min() - margin, xs.max() + margin + 1, ys.max() + margin + 1)
    if OUTER_ANY["dir"] is not None:
        chains = internal_edge_chains(img, roi, OUTER_ANY["dir"])
    else:
        chains = edge_chains(img, {"bg_model": bgm}, roi=roi)
    H, W = sel.shape
    best, best_score = None, -1e18
    for c in chains:
        P, _ = resample_polyline(c["pts"], 1.0, closed=c["closed"])
        if len(P) < 6:
            continue
        xi = np.clip(np.rint(P[:, 0]).astype(int), 0, W - 1)
        yi = np.clip(np.rint(P[:, 1]).astype(int), 0, H - 1)
        ins = sel[yi, xi]
        if not ins.any():
            continue
        if pick is not None:
            score = -np.min(np.hypot(*(P[ins] - pick).T))
        else:
            score = ins.sum()
        if score > best_score:
            best_score, best = score, (P, ins, c)
    if best is None:
        die("no outline edge found in the selection (is there a black line next to background?)")
    P, ins, c = best
    nout = orient_chain(P, c["pts"], c["out"], c["closed"])
    closed = c["closed"]
    # the selected run
    idx = np.nonzero(ins)[0]
    if closed and ins.all():
        return dict(P=P, nout=nout, closed=True, i0=0, i1=len(P) - 1, ends=("none", "none"))
    runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
    if closed and len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(P) - 1:
        # rotate so the wrapped run is contiguous
        shift = len(P) - runs[-1][0]
        P = np.roll(P, shift, 0)
        nout = np.roll(nout, shift, 0)
        ins = np.roll(ins, shift)
        idx = np.nonzero(ins)[0]
        runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
    if pick is not None:
        r = min(runs, key=lambda r: np.min(np.hypot(*(P[r] - pick).T)))
    else:
        r = max(runs, key=len)
    i0, i1 = int(r[0]), int(r[-1])
    if closed:
        # open it up: rotate so that the run starts at index ctx
        ctx = min(24, (len(P) - (i1 - i0 + 1)) // 2)
        shift = ctx - i0
        P = np.roll(P, shift, 0)
        nout = np.roll(nout, shift, 0)
        i0 += shift
        i1 += shift
        lo, hi = i0 - ctx, i1 + ctx
        P, nout = P[lo:hi + 1], nout[lo:hi + 1]
        i0 -= lo
        i1 -= lo
        ends = ("cut" if i0 > 0 else "join", "cut" if i1 < len(P) - 1 else "join")
        return dict(P=P, nout=nout, closed=False, i0=i0, i1=i1, ends=ends)
    ctx = 24
    lo, hi = max(0, i0 - ctx), min(len(P) - 1, i1 + ctx)
    ends = ("cut" if i0 > lo else "join", "cut" if i1 < hi else "join")
    P, nout = P[lo:hi + 1], nout[lo:hi + 1]
    return dict(P=P, nout=nout, closed=False, i0=i0 - lo, i1=i1 - lo, ends=ends)


def trace_chain(img, a):
    """Round 1: guided trace. The outer edge (luma EDGE_LEVEL crossing on the outside of the dark line) is searched
    along the normals of a rough guide polyline (--trace "x,y;..."), outward = --trace-out dx,dy. Samples where the
    line merges with another stroke (run much wider than the line) or jumps off the local trend are bridged by
    interpolation, so the chain runs straight through junctions instead of following the other stroke.
    The first and last --trace-ctx px of the guide are context (ramp) for cut ends."""
    from scipy.interpolate import splprep, splev
    G = np.array(parse_points(a.trace), float)
    k_ = min(3, len(G) - 1)
    tck, _ = splprep([G[:, 0], G[:, 1]], s=0, k=k_)
    Lg = float(np.sum(np.hypot(*np.diff(G, axis=0).T)))
    uu = np.linspace(0, 1, max(8, int(Lg * 4)))
    D = np.column_stack(splev(uu, tck))
    D, _ = resample_polyline(D, 1.0)
    N = len(D)
    d = np.gradient(D, axis=0)
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    nl = np.column_stack([-t[:, 1], t[:, 0]])
    od = np.array(parse_floats(a.trace_out, 2)) if a.trace_out else None
    if od is None:
        die("--trace needs --trace-out dx,dy")
    sgn = np.sign((nl @ od).sum()) or 1.0
    no = nl * sgn
    R = float(a.trace_r or 7.0)
    ss = np.arange(-R, R + 0.01, 0.25)
    X = D[:, 0:1] + no[:, 0:1] * ss[None]
    Y = D[:, 1:2] + no[:, 1:2] * ss[None]
    Lp = bilinear(img, X.ravel(), Y.ravel()).reshape(X.shape + (3,)) @ LUMA
    edge = np.full(N, np.nan)
    wid = np.full(N, np.nan)
    lev = EDGE_LEVEL
    i0s = np.argmin(np.abs(ss))
    for k in range(N):
        row = Lp[k]
        dark = row < lev
        if not dark.any():
            continue
        idx = np.nonzero(dark)[0]
        runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        r = min(runs, key=lambda r: 0 if r[0] <= i0s <= r[-1] else min(abs(r[0] - i0s), abs(r[-1] - i0s)))
        j = r[-1]
        if j + 1 >= len(ss):
            continue
        a_, b_ = row[j], row[j + 1]
        f = (lev - a_) / (b_ - a_) if b_ != a_ else 0.0
        edge[k] = ss[j] + f * 0.25
        wid[k] = (r[-1] - r[0] + 1) * 0.25
    ok = np.isfinite(edge)
    if ok.sum() < 6:
        die("trace: no line found along the guide")
    wmed = float(np.median(wid[ok]))
    ok &= wid <= wmed + float(a.trace_wtol or 2.5)
    ii = np.arange(N)
    for _ in range(3):
        if ok.sum() < 6:
            break
        e_f = np.interp(ii, ii[ok], edge[ok])
        trend = ndi.median_filter(e_f, size=21, mode="nearest")
        ok &= np.abs(edge - trend) <= float(a.trace_dtol or 1.6)
    e_f = np.interp(ii, ii[ok], edge[ok])
    bad = ~ok
    if bad.any():
        # bridge invalid stretches with a smooth curve through the valid neighbours (no step at the bridge ends)
        e_s = gsmooth1d(e_f, 3.0, False)
        e_f = np.where(ndi.binary_dilation(bad, iterations=3), e_s, e_f)
    P = D + no * e_f[:, None]
    ctx = int(a.trace_ctx if a.trace_ctx is not None else 24)
    ends = tuple((a.trace_ends or "cut,cut").split(","))
    i0 = ctx if ends[0] == "cut" else 0
    i1 = N - 1 - ctx if ends[1] == "cut" else N - 1
    a._trace_bridged = int(bad.sum())
    return dict(P=P, nout=no, closed=False, i0=i0, i1=i1, ends=ends)


def extract_center_chain(img, sel, pick, margin=24):
    core, ink, _ = ink_masks(img)
    ys, xs = np.nonzero(sel)
    x0, y0 = max(0, xs.min() - margin), max(0, ys.min() - margin)
    x1, y1 = min(img.shape[1], xs.max() + margin + 1), min(img.shape[0], ys.max() + margin + 1)
    sub = ink[y0:y1, x0:x1]
    brs = skeleton_branches(sub, min_len=5)
    H, W = sel.shape
    best, best_score = None, -1e18
    for b in brs:
        P = b + [x0, y0]
        P, _ = resample_polyline(P, 1.0)
        xi = np.clip(np.rint(P[:, 0]).astype(int), 0, W - 1)
        yi = np.clip(np.rint(P[:, 1]).astype(int), 0, H - 1)
        ins = sel[yi, xi]
        if not ins.any():
            continue
        score = -np.min(np.hypot(*(P[ins] - pick).T)) if pick is not None else ins.sum()
        if score > best_score:
            best_score, best = score, (P, ins)
    if best is None:
        die("no ink stroke found in the selection")
    P, ins = best
    idx = np.nonzero(ins)[0]
    runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
    r = min(runs, key=lambda r: np.min(np.hypot(*(P[r] - pick).T))) if pick is not None else max(runs, key=len)
    i0, i1 = int(r[0]), int(r[-1])
    ctx = 16
    lo, hi = max(0, i0 - ctx), min(len(P) - 1, i1 + ctx)
    d = np.gradient(P, axis=0)
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    nl = np.column_stack([-t[:, 1], t[:, 0]])

    def end_type(i, j_dir):
        if (j_dir < 0 and i > lo) or (j_dir > 0 and i < hi):
            return "cut"
        # ink beyond the end along the tangent (junction) ?
        tt = t[i] * j_dir
        for dist in (2.0, 3.0, 4.0):
            q = P[i] + tt * dist
            xq, yq = int(round(q[0])), int(round(q[1]))
            if 0 <= xq < W and 0 <= yq < H and luma(img[yq, xq][None])[0] < EDGE_LEVEL:
                return "join"
        return "free"

    ends = (end_type(i0, -1), end_type(i1, +1))
    return dict(P=P[lo:hi + 1], nout=-nl[lo:hi + 1], closed=False, i0=i0 - lo, i1=i1 - lo, ends=ends)


# ============================================================================ smoothing
def smooth_positions(Q, closed, Lc, robust_c, corners, wfix, iters=4):
    N = len(Q)
    lam = lam_for_cutoff(Lc, 3)
    k = gsmooth1d(curvature(gsmooth1d(Q, 2.0, closed), closed), 5.0, closed)
    rl = 1.0 / (1.0 + (np.abs(k) * Lc / np.pi) ** 6)
    nrows = N if closed else N - 3
    if closed:
        row = 0.5 * (np.roll(rl, -1) + np.roll(rl, -2))
    else:
        row = 0.5 * (rl[1:N - 2] + rl[2:N - 1])
    row = row[:nrows]
    w = wfix.copy()
    Z = whittaker(Q, w, lam, 3, closed, row, corners)
    if robust_c > 0:
        for _ in range(iters):
            r = np.hypot(*(Q - Z).T)
            hub = np.where(r <= robust_c, 1.0, robust_c / np.maximum(r, 1e-9))
            ww = np.where(wfix > 1.5, wfix, w * hub)
            Z = whittaker(Q, ww, lam, 3, closed, row, corners)
    return Z


def normals_of(Z, closed, corners=()):
    d = (np.roll(Z, -1, 0) - np.roll(Z, 1, 0)) if closed else np.gradient(Z, axis=0)
    for c in corners:  # one-sided tangents at corners
        if 0 < c < len(Z) - 1:
            d[c] = Z[c] - Z[c - 1]
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    return t, np.column_stack([-t[:, 1], t[:, 0]])


# ============================================================================ profile measurements
def measure_profiles(img, bgm, Q, nin, mode, bg_tol=4.5, bg_chroma=8.0):
    """Measure width, band, halo, clean depths and fill colours along the inward normals."""
    K = len(Q)
    T = np.arange(-12.0, 20.01, 0.25)
    nt = len(T)
    X = Q[:, 0:1] + nin[:, 0:1] * T[None]
    Y = Q[:, 1:2] + nin[:, 1:2] * T[None]
    C = bilinear(img, X, Y)                     # K, nt, 3
    Bm = bilinear(bgm, X, Y)
    L = C @ LUMA
    bandl = is_bandlike(C)
    bgl = (np.abs(C - Bm).max(-1) < bg_tol) & (chroma(C) < bg_chroma)
    inkl = L < EDGE_LEVEL
    i0 = int(np.argmin(np.abs(T)))            # t = 0
    step = T[1] - T[0]
    res = dict(w=np.full(K, np.nan), b=np.zeros(K), halo=np.zeros(K), tci=np.zeros(K), tco=np.zeros(K),
               out_bg=np.zeros(K, bool), band_rgb=np.full((K, 3), np.nan), fillB=np.zeros((K, 3)),
               slopeB=np.zeros((K, 3)), fillA=np.zeros((K, 3)), t_in=np.full(K, np.nan), t_out=np.zeros(K))
    for k in range(K):
        l = L[k]
        if mode == "edge":
            t_o = 0.0
            ja = i0
        else:
            # centre mode: outer (side A) crossing going backwards from the centre
            ja = i0
            while ja > 0 and l[ja] < 0.5 * (l[i0] + max(l[max(0, ja - 12):ja + 1].max(), l[i0] + 30)):
                ja -= 1
            t_o = T[ja]
        # inner half-rise crossing
        win = slice(i0, min(nt, i0 + int(8 / step)))
        jc = i0 + int(np.argmin(l[win]))
        core = l[jc]
        jp_end = min(nt, jc + int(6 / step) + 1)
        peak = l[jc:jp_end].max() if jp_end > jc + 1 else core
        if peak - core >= 30:
            half = core + 0.5 * (peak - core)
            j = jc
            while j < jp_end - 1 and l[j] < half:
                j += 1
            # subpixel
            if j > jc and l[j] != l[j - 1]:
                f = (half - l[j - 1]) / (l[j] - l[j - 1])
                t_in = T[j - 1] + f * step
            else:
                t_in = T[j]
            res["t_in"][k] = t_in
            res["w"][k] = t_in - t_o
        else:
            t_in = T[jc] + 1.0
        res["t_out"][k] = t_o
        # band (inside) run after the line
        j = int(np.searchsorted(T, t_in + 0.4))
        jb = j
        miss = 0
        while jb < nt and miss < 3:
            if bandl[k, jb] and not inkl[k, jb]:
                miss = 0
            else:
                miss += 1
            jb += 1
        jb -= miss
        bw = max(0.0, T[min(jb, nt - 1)] - T[min(j, nt - 1)]) if jb > j else 0.0
        if bw >= 1.0:
            jj = slice(j + 2, max(j + 3, jb - 2))
            cb = np.median(C[k, jj], 0)
            res["band_rgb"][k] = cb
            # subpixel band inner edge: where the colour is half-way between the band and the interior
            ci = C[k, min(nt - 1, jb + 6)]
            lo_j, hi_j = max(j, jb - 6), min(nt - 1, jb + 6)
            seg = C[k, lo_j:hi_j + 1]
            da = np.linalg.norm(seg - cb, axis=1)
            db = np.linalg.norm(seg - ci, axis=1)
            f = da / np.maximum(da + db, 1e-6)
            cross = np.nonzero((f[:-1] < 0.5) & (f[1:] >= 0.5))[0]
            if len(cross) and np.linalg.norm(cb - ci) > 25:
                c0 = cross[-1]
                fr_ = (0.5 - f[c0]) / max(f[c0 + 1] - f[c0], 1e-6)
                t_end = T[lo_j + c0] + fr_ * step
                bw = max(0.0, t_end - t_in)
        res["b"][k] = bw
        # clean interior depth (two passes): skip ink and band, then 3 interior-like samples in a row;
        # pass 2 requires the colour to match the deeper interior (rejects light fringes / mixed seams)
        jstart = int(np.searchsorted(T, t_in))
        run = 0
        tci = None
        jj = jstart
        while jj < nt:
            interior = (not inkl[k, jj]) and (not bandl[k, jj])
            run = run + 1 if interior else 0
            if run >= 3:
                tci = T[jj - 2]
                break
            jj += 1
        if tci is None:
            tci = T[-1] - 6
        jd0 = int(np.searchsorted(T, tci + 1.5))
        jd1 = int(np.searchsorted(T, tci + 4.5))
        deep = np.median(C[k, jd0:max(jd1, jd0 + 1)], 0)
        tol = max(16.0, 0.10 * float(deep @ LUMA))
        dist = np.abs(C[k] - deep).max(-1)
        run = 0
        jj = jstart
        tci2 = None
        while jj < nt:
            ok = dist[jj] < tol and not inkl[k, jj]
            run = run + 1 if ok else 0
            if run >= 3:
                tci2 = T[jj - 2]
                break
            jj += 1
        if tci2 is None or tci2 < tci:
            tci2 = tci
        res["tci"][k] = min(tci2, tci + 6.0) + 1.0
        # outside: halo (band-like, not background) then background
        # halo: band-like / grey pixels outside the line, beyond its own anti-aliased edge (t < -1.5)
        jo = int(np.searchsorted(T, t_o - 1.5))
        jh = jo
        while jh >= 0 and bandl[k, jh] and not bgl[k, jh]:
            jh -= 1
        res["halo"][k] = max(0.0, (t_o - 1.5) - T[max(jh, 0)]) if jh < jo else 0.0
        jo = int(np.searchsorted(T, t_o - 0.4))
        jj = jo
        run = 0
        tco = None
        lim = int(np.searchsorted(T, t_o - 11))
        while jj >= max(lim, 0):
            if mode == "edge":
                ok = bgl[k, jj]
            else:
                ok = (not inkl[k, jj]) and (not bandl[k, jj] or bgl[k, jj])
            run = run + 1 if ok else 0
            if run >= 3:
                tco = -(T[jj + 2] - 0.75)
                break
            jj -= 1
        if tco is None:
            res["out_bg"][k] = False
            tco = -(t_o - 1.25)
        else:
            res["out_bg"][k] = mode == "edge"
        res["tco"][k] = max(tco, 1.0)
    return res, T, C


def robust_fill(img, Q, nin, depth, sign, nb=2):
    """Median colour just beyond 'depth' along +-normal, pooled over +-nb neighbours; plus a gentle slope.
    Front patch: ink-dark and band-like samples are excluded from the pool (a definition stroke or old band just
    beyond the clean depth must not become the fill colour); farther samples are used when needed."""
    K = len(Q)
    ts = np.arange(0.5, 9.0, 1.0)
    X = Q[:, 0:1] + nin[:, 0:1] * sign * (depth[:, None] + ts[None])
    Y = Q[:, 1:2] + nin[:, 1:2] * sign * (depth[:, None] + ts[None])
    C = bilinear(img, X, Y)  # K,nt,3
    Lc = C @ LUMA
    okc = (Lc >= 105) & ~is_bandlike(C)
    far = bilinear(img, Q[:, 0] + nin[:, 0] * sign * (depth + 4.5), Q[:, 1] + nin[:, 1] * sign * (depth + 4.5))
    fill = np.zeros((K, 3))
    slope = np.zeros((K, 3))
    for k in range(K):
        lo, hi = max(0, k - nb), min(K, k + nb + 1)
        near = C[lo:hi, :3].reshape(-1, 3)
        okn = okc[lo:hi, :3].reshape(-1)
        if okn.sum() >= 3:
            pool = near[okn]
        else:
            allc = C[lo:hi].reshape(-1, 3)
            oka = okc[lo:hi].reshape(-1)
            pool = allc[oka] if oka.sum() >= 3 else near
        fill[k] = np.median(pool, 0)
        fv = far[lo:hi]
        fok = (fv @ LUMA >= 105)
        slope[k] = ((np.median(fv[fok], 0) if fok.any() else fill[k]) - fill[k]) / 4.0
    fill = gsmooth1d(fill, 1.0)
    slope = gsmooth1d(slope, 2.0)
    return fill, slope


# ============================================================================ build a spec from a base
def build_spec(img, bgm, noise, a, sel, pick, mode):
    if mode == "edge" and getattr(a, "trace", None):
        ch = trace_chain(img, a)
    elif mode == "edge":
        ch = extract_edge_chain(img, bgm, sel, pick)
    else:
        if pick is None:
            ys, xs = np.nonzero(sel)
            pick = np.array([xs.mean(), ys.mean()])
        ch = extract_center_chain(img, sel, pick)
    Q = ch["P"].copy()
    closed = ch["closed"]
    i0, i1 = ch["i0"], ch["i1"]
    if mode == "center" and not closed:
        # free ends: extend by about the stroke's half width (the skeleton stops short of the real tip);
        # join ends: bridge a small cut (<= 6 px) to the line the stroke runs into, 1 px into its core
        core_, ink_, _ = ink_masks(img)
        dt_ = ndi.distance_transform_edt(ink_)
        xi = np.clip(np.rint(Q[:, 0]).astype(int), 0, img.shape[1] - 1)
        yi = np.clip(np.rint(Q[:, 1]).astype(int), 0, img.shape[0] - 1)
        ext = float(np.clip(np.median(dt_[yi, xi]), 1.0, 3.0))
        Hh, Ww = img.shape[:2]

        def extension(end_pt, t, kind):
            t = t / max(np.hypot(*t), 1e-6)
            if kind == "free":
                return end_pt + t * np.arange(1, int(round(ext)) + 1)[:, None]
            if kind == "join":
                for dd in range(1, 7):
                    q = end_pt + t * dd
                    xq, yq = int(round(q[0])), int(round(q[1]))
                    if not (0 <= xq < Ww and 0 <= yq < Hh):
                        break
                    if luma(img[yq, xq][None])[0] < 60:
                        return end_pt + t * np.arange(1, dd + 1)[:, None]
            return np.zeros((0, 2))

        add_s = extension(Q[0], Q[0] - Q[min(len(Q) - 1, 3)], ch["ends"][0]) if i0 == 0 else np.zeros((0, 2))
        add_e = extension(Q[-1], Q[-1] - Q[max(0, len(Q) - 4)], ch["ends"][1]) if i1 == len(Q) - 1 else np.zeros((0, 2))
        add_s = add_s[::-1]
        Q = np.vstack([add_s, Q, add_e])
        nout_ = np.vstack([np.repeat(ch["nout"][:1], len(add_s), 0), ch["nout"], np.repeat(ch["nout"][-1:], len(add_e), 0)])
        i1 = i1 + len(add_s) + len(add_e) if i1 == len(ch["P"]) - 1 else i1 + len(add_s)
        if i0 != 0:
            i0 += len(add_s)
        ch = dict(ch, nout=nout_)
    N = len(Q)
    insel = np.zeros(N, bool)
    insel[i0:i1 + 1] = True
    nout0 = ch["nout"]
    # ---- guides (splice user polylines in place of the curve between their ends)
    guide_flag = np.zeros(N, bool)
    for g in (a.guide or []):
        G = parse_points(g)
        if len(G) < 2:
            continue
        tree = cKDTree(Q)
        _, ia = tree.query(G[0])
        _, ib = tree.query(G[-1])
        if ia > ib:
            ia, ib = ib, ia
            G = G[::-1]
        Gr, _ = resample_polyline(G, 1.0)
        Q = np.vstack([Q[:ia], Gr, Q[ib + 1:]])
        insel = np.concatenate([insel[:ia], np.ones(len(Gr), bool), insel[ib + 1:]])
        guide_flag = np.concatenate([guide_flag[:ia], np.ones(len(Gr), bool), guide_flag[ib + 1:]])
        nout0 = np.vstack([nout0[:ia], np.repeat(nout0[ia:ia + 1], len(Gr), 0), nout0[ib + 1:]])
        N = len(Q)
    idx = np.nonzero(insel)[0]
    i0, i1 = int(idx[0]), int(idx[-1])
    # ---- weights / corners
    wfix = np.ones(N)
    wfix[guide_flag] = 6.0
    if not closed:
        if ch["ends"][0] == "cut":
            wfix[:i0] = 3.0
        else:
            wfix[:min(2, N)] = 60.0
        if ch["ends"][1] == "cut":
            wfix[i1 + 1:] = 3.0
        else:
            wfix[max(0, N - 2):] = 60.0
    corners = []
    for cs in (a.corner or []):
        p = np.array(parse_floats(cs, 2))
        dd = np.hypot(*(Q - p).T)
        c = int(np.argmin(dd))
        if dd[c] <= 8 and 2 < c < N - 3:
            corners.append(c)
            wfix[c] = 100.0
    # ---- smoothing
    Lc = a.smooth
    Z = smooth_positions(Q, closed, Lc, a.robust, corners, wfix)
    # blend back to the original at cut ends (exact continuity with the untouched line)
    ramp = np.ones(N)
    R = max(4, int(a.ramp))
    if not closed:
        if ch["ends"][0] == "cut":
            ramp[:i0 + 1] = 0
            ramp[i0:i0 + R] = smoothstep(np.arange(min(R, N - i0)) / R)
        if ch["ends"][1] == "cut":
            ramp[i1:] = 0
            rr = smoothstep(np.arange(min(R, i1 + 1)) / R)
            ramp[i1 - len(rr) + 1:i1 + 1] = np.minimum(ramp[i1 - len(rr) + 1:i1 + 1], rr[::-1])
    Z = Q * (1 - ramp[:, None]) + Z * ramp[:, None]
    Z_pre = Z.copy()
    # ---- nudges and pushes
    t_s, n_left = normals_of(Z, closed, corners)
    nout = n_left * np.sign((n_left * nout0).sum())
    disp = np.zeros_like(Z)
    for s in (a.nudge or []):
        x, y, dx, dy, r = parse_floats(s, 5)
        f = 0.5 * (1 + np.cos(np.pi * np.clip(np.hypot(*(Z - [x, y]).T) / r, 0, 1)))
        disp += f[:, None] * np.array([dx, dy])
    for s in (a.push or []):
        x, y, d, r = parse_floats(s, 4)
        f = 0.5 * (1 + np.cos(np.pi * np.clip(np.hypot(*(Z - [x, y]).T) / r, 0, 1)))
        disp += f[:, None] * nout * d
    if np.abs(disp).max() > 0:
        Z = Z + disp * ramp[:, None]
        # light re-smoothing to remove any kink the reshape introduced
        Z2 = smooth_positions(Z, closed, max(8.0, Lc * 0.5), 0.0, corners, np.where(ramp < 1, 50.0, 1.0))
        Z = Z * (1 - ramp[:, None]) + Z2 * ramp[:, None]
        t_s, n_left = normals_of(Z, closed, corners)
        nout = n_left * np.sign((n_left * nout0).sum())
    nin = -nout
    # ---- measurements on the ORIGINAL edge points with the smooth normals of the original curve
    Zs = Z_pre  # the smoothed ORIGINAL curve (before nudges/pushes), used for classifying the old pixels
    _, nl_o = normals_of(Zs, closed, corners)
    nin_o = -(nl_o * np.sign((nl_o * nout0).sum()))
    M, T, _ = measure_profiles(img, bgm, Q, nin_o, mode)
    # ---- width profile
    w_raw = M["w"].copy()
    valid = np.isfinite(w_raw) & (w_raw > 0.6) & (w_raw < 14)
    if valid.sum() < 3:
        die("could not measure the line width along this contour")
    lo_p, hi_p = np.percentile(w_raw[valid], [12, 88])
    w_med = float(np.median(w_raw[valid]))
    wv = np.where(valid, np.clip(w_raw, lo_p, hi_p), w_med)
    ww = valid.astype(float)
    Lw = lam_for_cutoff(a.width_smooth, 2)
    wsm = whittaker(wv, ww + 1e-3, Lw, 2, closed)
    for _ in range(3):
        r = np.abs(wv - wsm)
        hub = np.where(r <= 0.5, 1.0, 0.5 / np.maximum(r, 1e-9))
        wsm = whittaker(wv, ww * hub + 1e-3, Lw, 2, closed)
    w_orig_local = gsmooth1d(np.where(valid, w_raw, wsm), 2.0, closed)  # for the cut-end match
    w_new = wsm.copy()
    if a.width_target:
        w_new *= a.width_target / max(np.median(w_new[insel]), 0.5)
    w_new *= a.width_scale
    # heavier under convex curves (curvature sign relative to outward normal)
    kap = gsmooth1d(curvature(Z, closed), 8.0, closed)
    conv = -kap * np.sign((n_left * nout).sum(1))  # >0 where the contour bulges outward
    if mode == "edge" and a.curve_weight:
        w_new *= 1 + a.curve_weight * np.clip(conv * 30.0, 0, 1)
    for s_ in (getattr(a, "width_at", None) or []):  # round 1: local width target (cosine falloff over r px)
        vals_ = parse_floats(s_)
        x_, y_, wt_, r_ = vals_[:4]
        r0_ = vals_[4] if len(vals_) > 4 else 0.0
        f_ = 0.5 * (1 + np.cos(np.pi * np.clip((np.hypot(*(Z - [x_, y_]).T) - r0_) / r_, 0, 1)))
        w_new = w_new * (1 - f_) + wt_ * f_
    if a.width_min:
        w_new = np.maximum(w_new, a.width_min)
    if a.width_max:
        w_new = np.minimum(w_new, a.width_max)
    # tapers
    tip = a.tip
    s_arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Z, axis=0).T))])
    tap = np.ones(N)
    ends = list(ch["ends"])

    def apply_taper(at_start, Lt):
        if Lt <= 0:
            return
        u = (s_arc - s_arc[i0]) if at_start else (s_arc[i1] - s_arc)
        x = np.clip(u / Lt, 0, 1)
        prof = 0.5 * (x + smoothstep(x))
        tap[:] = np.minimum(tap, np.where(u < 0, 0.0, prof))

    ts_ = a.taper_start if a.taper_start is not None else (min(14.0, 0.25 * (s_arc[i1] - s_arc[i0])) if ends[0] == "free" else 0)
    te_ = a.taper_end if a.taper_end is not None else (min(14.0, 0.25 * (s_arc[i1] - s_arc[i0])) if ends[1] == "free" else 0)
    for s in (a.taper_at or []):
        x, y, Lt = parse_floats(s, 3)
        if np.hypot(*(Z[i0] - [x, y])) < np.hypot(*(Z[i1] - [x, y])):
            ts_ = Lt
        else:
            te_ = Lt
    apply_taper(True, ts_)
    apply_taper(False, te_)
    if ts_ > 0:
        ends[0] = "taper"
    if te_ > 0:
        ends[1] = "taper"
    w_new = tip + (w_new - tip) * tap
    # ---- band
    band_mode = a.band
    b_meas = M["b"]
    halo = M["halo"]
    present = ((b_meas >= 1.0) | (halo >= 1.0)).astype(float)
    if mode == "center":
        band_mode = "off" if band_mode == "auto" else band_mode
    frac_present = present[insel].mean() if insel.any() else 0
    if band_mode == "auto":
        band_on = frac_present >= 0.3
    else:
        band_on = band_mode in ("on", "full")
    brgb = M["band_rgb"]
    okb = np.isfinite(brgb[:, 0])
    if a.band_color:
        band_col = np.tile(np.array(parse_floats(a.band_color, 3)), (N, 1))
    elif okb.sum() >= 3:
        med = np.median(brgb[okb], 0)
        fillc = np.where(okb[:, None], brgb, med)
        band_col = gsmooth1d(fillc, 12.0, closed)
    else:
        band_col = np.tile(np.array([176.0, 184.0, 197.0]), (N, 1))
    if band_on:
        bmeas_in = b_meas[(b_meas >= 1.0) & insel]
        bmeas_out = halo[(halo >= 1.0) & insel]
        pool = bmeas_in if len(bmeas_in) >= 5 else (bmeas_out if len(bmeas_out) >= 5 else np.array([4.0]))
        b_t = a.band_width if a.band_width else float(np.clip(np.median(pool), 1.5, 14))
        if band_mode == "full":
            pres = np.ones(N)
        else:
            p = present.copy()
            # close gaps < 25 px, drop islands < 15 px
            pb = p > 0.5
            pb = ndi.binary_closing(pb, structure=np.ones(25)) | pb
            lab, n = ndi.label(pb)
            for j in range(1, n + 1):
                if (lab == j).sum() < 15:
                    pb[lab == j] = False
            pres = gsmooth1d(pb.astype(float), float(getattr(a, "band_soft", None) or 5.0), closed)
            pres = smoothstep((pres - 0.15) / 0.7)
        b_new = b_t * pres * np.clip(tap * 1.25 - 0.25, 0, 1)
        for s_ in (getattr(a, "band_at", None) or []):  # round 1: local band width (cosine falloff over r px)
            vals_ = parse_floats(s_)
            x_, y_, bt_, r_ = vals_[:4]
            r0_ = vals_[4] if len(vals_) > 4 else 0.0
            f_ = 0.5 * (1 + np.cos(np.pi * np.clip((np.hypot(*(Z - [x_, y_]).T) - r0_) / r_, 0, 1)))
            b_new = b_new * (1 - f_) + bt_ * f_
    else:
        b_t = 0.0
        b_new = np.zeros(N)
    # match the original line width and band at cut ends (inside width; a halo can't be matched -> fade).
    # The ramp is at least --width-ramp px and longer when the change is big (8 px per px of band change,
    # 16 px per px of line width change), so the band narrows or widens gradually instead of stepping.
    b_orig_local = gsmooth1d(b_meas, 6.0, closed)
    col_orig_local = gsmooth1d(np.where(okb[:, None], brgb, band_col), 6.0, closed)
    wramp = np.ones(N)
    RW = max(R, int(a.width_ramp))
    span = max(1, i1 - i0)
    if not closed:
        if ch["ends"][0] == "cut":
            j = min(i0 + RW, i1)
            L0 = int(min(max(RW, 8 * abs(b_new[j] - b_orig_local[i0]), 16 * abs(w_new[j] - w_orig_local[i0])), span / 2.5))
            L0 = max(L0, 2)
            wramp[:i0 + 1] = 0
            wramp[i0:i0 + L0] = smoothstep(np.arange(min(L0, N - i0)) / L0)
        if ch["ends"][1] == "cut":
            j = max(i1 - RW, i0)
            L1 = int(min(max(RW, 8 * abs(b_new[j] - b_orig_local[i1]), 16 * abs(w_new[j] - w_orig_local[i1])), span / 2.5))
            L1 = max(L1, 2)
            wramp[i1:] = 0
            rr = smoothstep(np.arange(min(L1, i1 + 1)) / L1)
            wramp[i1 - len(rr) + 1:i1 + 1] = np.minimum(wramp[i1 - len(rr) + 1:i1 + 1], rr[::-1])
    # the original's own width jitter must not ride into the ramp: it starts from the lightly smoothed original
    # exactly at the cut and moves to a heavily smoothed one as the ramp proceeds
    # (only the last ~6 px before the cut follow the original's exact local width)
    tail = np.ones(N)
    if not closed:
        idx = np.arange(N)
        if ch["ends"][0] == "cut":
            tail = np.minimum(tail, smoothstep((idx - i0) / 6.0))
        if ch["ends"][1] == "cut":
            tail = np.minimum(tail, smoothstep((i1 - idx) / 6.0))
    w_orig_soft = gsmooth1d(w_orig_local, 8.0, closed)
    w_orig_mix = w_orig_local * (1 - tail) + w_orig_soft * tail
    w_new = w_orig_mix * (1 - wramp) + w_new * wramp
    band_col = col_orig_local * (1 - wramp[:, None]) + band_col * wramp[:, None]
    b_orig_soft = gsmooth1d(b_orig_local, 8.0, closed)
    b_new = (b_orig_local * (1 - tail) + b_orig_soft * tail) * (1 - wramp) + b_new * wramp
    # ---- ink colour from the old line core
    if a.ink_color:
        ink_col = np.array(parse_floats(a.ink_color, 3))
    else:
        core_samples = []
        for k in np.nonzero(insel & valid)[0][::2]:
            t_mid = 0.5 * (M["t_out"][k] + M["t_in"][k])
            core_samples.append(bilinear(img, np.array([Q[k, 0] + nin_o[k, 0] * t_mid]), np.array([Q[k, 1] + nin_o[k, 1] * t_mid]))[0])
        cs = np.array(core_samples) if core_samples else np.array([[15.0, 10, 10]])
        darkest = cs[(cs @ LUMA) <= np.percentile(cs @ LUMA, 40)]
        ink_col = np.median(darkest, 0)
    # round 1: per-sample ink colour, crossfaded from the old line's own core colour at cut ends (no colour seam
    # where a re-ink meets an untouched line)
    ink_arr = np.tile(np.asarray(ink_col, float), (N, 1))
    if not closed and (wramp < 1).any():
        loc = np.full((N, 3), np.nan)
        for k in range(N):
            if not (np.isfinite(M["t_out"][k]) and np.isfinite(M["t_in"][k])):
                continue
            tt = np.arange(M["t_out"][k], M["t_in"][k] + 0.01, 0.5)
            cc = bilinear(img, Q[k, 0] + nin_o[k, 0] * tt, Q[k, 1] + nin_o[k, 1] * tt)
            loc[k] = cc[np.argmin(cc @ LUMA)]
        okl = np.isfinite(loc[:, 0]) & ((loc @ LUMA) < 60)
        if okl.sum() >= 3:
            ii = np.arange(N)
            loc = np.column_stack([np.interp(ii, ii[okl], loc[okl, c]) for c in range(3)])
            loc = gsmooth1d(loc, 3.0, closed)
            ink_arr = loc * (1 - wramp[:, None]) + ink_arr * wramp[:, None]
    # ---- fills
    tci_m, tco_m = M["tci"].copy(), M["tco"].copy()
    if mode == "center" and valid.any() and (~valid).any():
        # samples with no measurable stroke (tips, extensions): take the nearest measured sample's depths
        vi = np.nonzero(valid)[0]
        near = vi[np.argmin(np.abs(np.arange(N)[:, None] - vi[None]), axis=1)]
        tci_m = np.where(valid, tci_m, tci_m[near])
        tco_m = np.where(valid, tco_m, tco_m[near])
    tci = ndi.maximum_filter1d(tci_m, 7, mode="wrap" if closed else "nearest")
    tco = ndi.maximum_filter1d(tco_m, 7, mode="wrap" if closed else "nearest")
    fillB, slopeB = robust_fill(img, Q, nin_o, tci, +1)
    fillA, slopeA = robust_fill(img, Q, nin_o, tco, -1)
    if mode == "center":
        slopeA[:] = 0
        slopeB[:] = 0
        if valid.any() and (~valid).any():
            fillA = np.where(valid[:, None], fillA, fillA[near])
            fillB = np.where(valid[:, None], fillB, fillB[near])
    a_off = np.zeros(N) if mode == "edge" else -0.5 * w_new
    spec = dict(version=VERSION, mode=mode, closed=bool(closed), ends=ends, i0=i0, i1=i1,
                options={k: v for k, v in vars(a).items() if k not in ("base", "out", "from_json")},
                curve=Z, nin=nin, w=w_new, b=b_new, a=a_off, band_col=band_col, ink_col=ink_col, ink_arr=ink_arr, corners=corners,
                valid=insel, ramp=ramp, xfade=float(a.xfade), sharpen=float(a.sharpen),
                orig=dict(Q=Q, Zs=Zs, e=((Q - Zs) * nin_o).sum(1), nin=nin_o, tci=tci, tco=tco, out_bg=M["out_bg"], fillB=fillB, slopeB=slopeB,
                          fillA=fillA, slopeA=slopeA, w_raw=w_raw, b_raw=b_meas, halo=halo),
                stats=dict(w_raw_med=w_med, w_raw_p12=float(lo_p), w_raw_p88=float(hi_p),
                           w_new_med=float(np.median(w_new[insel])), band_target=b_t, band_present=float(frac_present),
                           halo_frac=float((halo[insel] >= 1).mean()) if insel.any() else 0.0,
                           max_shift=float(np.max(np.hypot(*(Z - Q).T)[insel])) if insel.any() else 0.0,
                           ink_col=ink_col.tolist(), band_col_med=np.median(band_col[insel], 0).tolist()))
    # control points for hand editing (every 4 px + ends + corners)
    keep = set(range(0, N, 4)) | {0, N - 1, i0, i1} | set(corners)
    ci = np.array(sorted(keep))
    spec["ctrl"] = [[round(float(Z[i, 0]), 3), round(float(Z[i, 1]), 3), round(float(w_new[i]), 3),
                     round(float(b_new[i]), 3), int(i in corners), int(insel[i])] for i in ci]
    spec["ctrl_index"] = ci
    return spec


def spec_from_ctrl(spec):
    """Rebuild the dense 1-px curve from (possibly hand-edited) control points."""
    C = np.array(spec["ctrl"], float)
    closed = spec["closed"]
    pts, w, b = C[:, :2], C[:, 2], C[:, 3]
    corner = C[:, 4] > 0
    vflag = C[:, 5] > 0
    cuts = [0] + [i for i in range(1, len(C) - 1) if corner[i]] + [len(C) - 1]
    outP, outW, outB, outV, outCorner = [], [], [], [], []
    for a_, b_ in zip(cuts[:-1], cuts[1:]):
        seg = pts[a_:b_ + 1]
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(seg, axis=0).T))])
        if len(seg) >= 3 and s[-1] > 0:
            csx = CubicSpline(s, seg[:, 0], bc_type="natural")
            csy = CubicSpline(s, seg[:, 1], bc_type="natural")
            n = max(2, int(round(s[-1])) + 1)
            ss = np.linspace(0, s[-1], n)
            P = np.column_stack([csx(ss), csy(ss)])
        else:
            ss = np.linspace(0, s[-1] if s[-1] > 0 else 1, max(2, int(round(s[-1])) + 1))
            P = np.column_stack([np.interp(ss, s, seg[:, 0]), np.interp(ss, s, seg[:, 1])])
        ws = np.interp(ss, s, w[a_:b_ + 1])
        bs = np.interp(ss, s, b[a_:b_ + 1])
        vseg = vflag[a_:b_ + 1]
        hi_ = np.clip(np.searchsorted(s, ss - 1e-6), 0, len(s) - 1)
        lo_ = np.clip(np.searchsorted(s, ss + 1e-6) - 1, 0, len(s) - 1)
        vs = vseg[lo_] & vseg[hi_]  # valid only between two valid control points
        if outP:
            P, ws, bs, vs = P[1:], ws[1:], bs[1:], vs[1:]
            outCorner.append(sum(len(p) for p in outP) - 1)
        outP.append(P)
        outW.append(ws)
        outB.append(bs)
        outV.append(vs)
    Z = np.vstack(outP)
    spec = dict(spec)
    spec["curve"] = Z
    spec["w"] = np.concatenate(outW)
    spec["b"] = np.concatenate(outB)
    spec["valid"] = np.concatenate(outV)
    spec["corners"] = outCorner
    t, nl = normals_of(Z, closed, outCorner)
    ref = np.array(spec["nin_ref"]) if "nin_ref" in spec else None
    nin_old = np.array(spec["nin"])
    _, k = cKDTree(np.array(spec["curve_old"])).query(Z)
    s = np.sign((nl * nin_old[k]).sum())
    spec["nin"] = nl * s
    bc = np.array(spec["band_col"])
    spec["band_col"] = bc[k]
    spec["a"] = np.zeros(len(Z)) if spec["mode"] == "edge" else -0.5 * spec["w"]
    return spec


def spec_apply_ctrl_edits(J):
    """Apply hand edits of the control points as deltas on the stored dense curve.

    Unedited control points reproduce the stored render exactly. Edited x, y, w, b are interpolated as a smooth
    (natural cubic) delta between control points, within each corner-free piece; a changed valid flag switches the
    samples half-way to the neighbouring control points. Returns None when the edit cannot be expressed as deltas
    (control points added or removed, corner flags changed): the caller then rebuilds from the control points."""
    if "ctrl_index" not in J:
        return None
    C = np.array(J["ctrl"], float)
    ci = np.asarray(J["ctrl_index"], int)
    Z0 = np.asarray(J["curve"], float)
    N = len(Z0)
    if len(C) != len(ci) or ci.max() >= N:
        return None
    w0 = np.asarray(J["w"], float)
    b0 = np.asarray(J["b"], float)
    v0 = np.asarray(J["valid"], bool)
    corners = list(J.get("corners", []))
    cset = set(int(c) for c in corners)
    if any((int(C[j, 4]) > 0) != (int(ci[j]) in cset) for j in range(len(ci))):
        return None
    ref = np.column_stack([Z0[ci, 0], Z0[ci, 1], w0[ci], b0[ci]])
    D = C[:, :4] - np.round(ref, 3)
    D[np.abs(D) < 2e-3] = 0.0
    vflag = C[:, 5] > 0
    vchg = vflag != v0[ci]
    spec = dict(J)
    for k in ("curve", "nin", "w", "b", "a", "band_col", "valid"):
        spec[k] = np.asarray(J[k])
    spec["valid"] = spec["valid"].astype(bool)
    if not D.any() and not vchg.any():
        return spec
    # delta along the stored parametrisation, piecewise between corners
    dense = np.zeros((N, 4))
    cuts = sorted(set([0, N - 1] + [c for c in cset if 0 < c < N - 1]))
    for a_, z_ in zip(cuts[:-1], cuts[1:]):
        sel = (ci >= a_) & (ci <= z_)
        xi = ci[sel]
        if len(xi) < 2:
            continue
        rng = np.arange(a_, z_ + 1)
        for col in range(4):
            yv = D[sel, col]
            if not yv.any():
                continue
            if len(xi) >= 3:
                dense[rng, col] = CubicSpline(xi, yv, bc_type="natural")(rng)
            else:
                dense[rng, col] = np.interp(rng, xi, yv)
    Z = Z0 + dense[:, :2]
    if dense[:, :2].any():
        _, n_new = normals_of(Z, J["closed"], corners)
        _, n_old = normals_of(Z0, J["closed"], corners)
        sgn = np.sign((n_old * spec["nin"]).sum(1, keepdims=True))
        sgn[sgn == 0] = 1
        nin = spec["nin"] + sgn * (n_new - n_old)
        spec["nin"] = nin / np.maximum(np.hypot(nin[:, 0], nin[:, 1])[:, None], 1e-9)
    spec["curve"] = Z
    spec["w"] = np.maximum(w0 + dense[:, 2], 0.0)
    spec["b"] = np.maximum(b0 + dense[:, 3], 0.0)
    if J["mode"] != "edge":
        spec["a"] = -0.5 * spec["w"]
    v = spec["valid"].copy()
    for j in np.nonzero(vchg)[0]:
        lo = ci[j - 1] if j > 0 else 0
        hi = ci[j + 1] if j + 1 < len(ci) else N - 1
        v[(lo + ci[j]) // 2:(ci[j] + hi) // 2 + 1] = vflag[j]
    spec["valid"] = v
    return spec


def mix_distance(p, a, b, c):
    """Per pixel RGB distance from p to the triangle (a, b, c) of colours (here: ink, band, fill) = how far p is from
    any blend of them; also the weight of b (band) in the closest blend."""
    p = p.astype(np.float64)
    v0, v1, v2 = b - a, c - a, p - a
    d00 = (v0 * v0).sum(-1)
    d01 = (v0 * v1).sum(-1)
    d11 = (v1 * v1).sum(-1)
    d20 = (v2 * v0).sum(-1)
    d21 = (v2 * v1).sum(-1)
    den = d00 * d11 - d01 * d01
    den = np.where(np.abs(den) < 1e-6, 1e-6, den)
    wb = (d11 * d20 - d01 * d21) / den
    wc = (d00 * d21 - d01 * d20) / den
    wa = 1 - wb - wc
    inside = (wa >= 0) & (wb >= 0) & (wc >= 0)
    proj = a + wb[..., None] * v0 + wc[..., None] * v1
    best = np.where(inside, np.linalg.norm(p - proj, axis=-1), np.inf)
    tb = np.where(inside, wb, 0.0)
    for (x, y, bw) in ((a, b, (0.0, 1.0)), (b, c, (1.0, 0.0)), (a, c, (0.0, 0.0))):
        xy = y - x
        t = np.clip(((p - x) * xy).sum(-1) / np.maximum((xy * xy).sum(-1), 1e-6), 0, 1)
        d = np.linalg.norm(p - (x + t[..., None] * xy), axis=-1)
        wb_seg = bw[0] * (1 - t) + bw[1] * t
        upd = d < best
        best = np.where(upd, d, best)
        tb = np.where(upd, wb_seg, tb)
    return best, tb


# ============================================================================ render
def render(img, bgm, noise, spec, protect=None, ss=4, seed=1):
    Z = np.asarray(spec["curve"], float)
    nin = np.asarray(spec["nin"], float)
    w = np.asarray(spec["w"], float)
    b = np.asarray(spec["b"], float)
    aoff = np.asarray(spec["a"], float)
    valid = np.asarray(spec["valid"], bool)
    band_col = np.asarray(spec["band_col"], float)
    ink_col = np.asarray(spec["ink_col"], float)
    O = spec["orig"]
    Qo = np.asarray(O["Q"], float)
    nino = np.asarray(O["nin"], float)
    tci = np.asarray(O["tci"], float)
    tco = np.asarray(O["tco"], float)
    out_bg = np.asarray(O["out_bg"], bool)
    fillB = np.asarray(O["fillB"], float)
    slopeB = np.asarray(O["slopeB"], float)
    fillA = np.asarray(O["fillA"], float)
    slopeA = np.asarray(O["slopeA"], float)
    H, W, _ = img.shape
    mode = spec["mode"]
    # dense curve (0.2 px) for the supersampled classification
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Z, axis=0).T))])
    sd = np.arange(0, s[-1] + 1e-9, 0.2)
    idx_f = np.interp(sd, s, np.arange(len(Z)))
    Zd = np.column_stack([np.interp(sd, s, Z[:, 0]), np.interp(sd, s, Z[:, 1])])
    ni = np.round(idx_f).astype(int)
    lo_i = np.floor(idx_f).astype(int)
    hi_i = np.minimum(lo_i + 1, len(Z) - 1)
    fr = (idx_f - lo_i)[:, None]
    nd = nin[lo_i] * (1 - fr) + nin[hi_i] * fr
    for c in spec.get("corners", []):  # keep one-sided normals at corners
        m = (ni == c)
        nd[m] = nin[c]
    nd /= np.maximum(np.hypot(nd[:, 0], nd[:, 1])[:, None], 1e-9)
    td = np.column_stack([nd[:, 1], -nd[:, 0]])
    wd = np.interp(sd, s, w)
    bd = np.interp(sd, s, b)
    ad = np.interp(sd, s, aoff)
    vd = valid[ni]
    if not spec["closed"]:
        vd[0] = vd[-1] = False
    ends = list(spec.get("ends", ("cut", "cut")))
    cap_ends = []
    if not spec["closed"]:
        if ends[0] in ("free", "taper"):
            cap_ends.append(0)
        if ends[1] in ("free", "taper"):
            cap_ends.append(len(Zd) - 1)
    # ROI
    reach = float(max(np.max(wd + bd + np.abs(ad)), np.max(tci), np.max(tco))) + 6
    allp = np.vstack([Zd[vd], Qo])
    x0 = int(max(0, np.floor(allp[:, 0].min() - reach)))
    y0 = int(max(0, np.floor(allp[:, 1].min() - reach)))
    x1 = int(min(W, np.ceil(allp[:, 0].max() + reach) + 1))
    y1 = int(min(H, np.ceil(allp[:, 1].max() + reach) + 1))
    rw, rh = x1 - x0, y1 - y0
    # supersampled points
    gx = x0 - 0.5 + (np.arange(rw * ss) + 0.5) / ss
    gy = y0 - 0.5 + (np.arange(rh * ss) + 0.5) / ss
    GX, GY = np.meshgrid(gx, gy)
    G = np.column_stack([GX.ravel(), GY.ravel()])
    tree = cKDTree(Zd)
    dist, k = tree.query(G, distance_upper_bound=reach + 2)
    far = ~np.isfinite(dist)
    k = np.where(far, 0, k)
    rel = G - Zd[k]
    d = (rel * nd[k]).sum(1)
    lat = np.abs((rel * td[k]).sum(1))
    inr = vd[k] & ~far & (lat < 0.35)
    a_ = ad[k]
    cls = np.full(len(G), 3, np.int8)
    cls[d < a_] = 0
    cls[(d >= a_) & (d < a_ + wd[k])] = 1
    cls[(d >= a_ + wd[k]) & (d < a_ + wd[k] + bd[k])] = 2
    capzone = np.zeros(len(G), bool)
    for ce in cap_ends:  # a free / tapered end: the old tip beyond the new end is rebuilt too
        sl_ = slice(max(0, ce - 30), ce + 1) if ce > 0 else slice(0, 31)
        cap_r = float(np.max(wd[sl_] + bd[sl_] + np.abs(ad[sl_]))) + 2.5
        cz = (k == ce) & ~far & (dist < cap_r)
        capzone |= cz
        tipd = dist[cz]
        cc = np.where(d[cz] < a_[cz], 0, 3).astype(np.int8)
        cc[tipd < 0.5 * wd[ce]] = 1
        cls[cz] = cc
    inr |= capzone
    cls = cls.reshape(rh * ss, rw * ss)
    inr = inr.reshape(rh * ss, rw * ss)

    def bsum(m):
        return m.reshape(rh, ss, rw, ss).sum((1, 3)).astype(np.float64) / (ss * ss)

    f0, f1, f2, f3 = (bsum(cls == c) for c in range(4))
    sh = float(spec.get("sharpen", 1.0) or 1.0)
    if sh != 1.0:  # steeper anti-aliasing ramp on the ink edges (1.0 = exact box-filter coverage)
        f1s = np.where((f1 > 0) & (f1 < 1), np.clip((f1 - 0.5) * sh + 0.5, 0, 1), f1)
        rest = f0 + f2 + f3
        sc = np.where(rest > 1e-9, (1 - f1s) / np.maximum(rest, 1e-9), 0.0)
        f0, f2, f3 = f0 * sc, f2 * sc, f3 * sc
        f1 = f1s
    finr = bsum(inr)
    # per-pixel original classification
    px, py = np.meshgrid(np.arange(x0, x1, dtype=float), np.arange(y0, y1, dtype=float))
    Pp = np.column_stack([px.ravel(), py.ravel()])
    Zs_o = np.asarray(O["Zs"], float) if "Zs" in O else Qo
    e_o = np.asarray(O["e"], float) if "e" in O else np.zeros(len(Qo))
    treo = cKDTree(Zs_o)
    _, ko = treo.query(Pp)
    relo = Pp - Zs_o[ko]
    do = (relo * nino[ko]).sum(1) - e_o[ko]
    tto = np.column_stack([nino[:, 1], -nino[:, 0]])
    lato = np.abs((relo * tto[ko]).sum(1))
    beyond = lato > 1.6  # beyond the ends of the original chain: treat as clean (except old ink near a free end)
    if cap_ends:
        capR = bsum(capzone.reshape(rh * ss, rw * ss)).ravel() > 0
        Lpix = luma(img[y0:y1, x0:x1]).ravel()
        beyond = beyond & ~(capR & (Lpix < 150))
    cleanB = (do >= tci[ko]) | beyond
    cleanA = (do <= -tco[ko]) | beyond
    cleanB = cleanB.reshape(rh, rw)
    cleanA = cleanA.reshape(rh, rw)
    orig = img[y0:y1, x0:x1].astype(np.float64)
    # pixel-level refinement near the measured depths: leftover ink / band / fringe / halo pixels are dirty
    doR_ = do.reshape(rh, rw)
    koR_ = ko.reshape(rh, rw)
    near_in = (doR_ >= tci[koR_]) & (doR_ < tci[koR_] + 2.5) & ~beyond.reshape(rh, rw)
    fB = fillB[koR_]
    o32 = orig.astype(np.float32)
    greyer = chroma(o32) < 0.6 * chroma(fB.astype(np.float32))
    inkish = (luma(o32) < EDGE_LEVEL) & (chroma(o32) < 30)
    # colours of the old line material at each pixel: ink, band (local band colour of the curve), inside fill
    _, kp = tree.query(Pp)
    bcol = band_col[np.clip(ni[kp], 0, len(band_col) - 1)].reshape(rh, rw, 3)
    inkc = np.broadcast_to(ink_col, orig.shape)
    d_mix, t_band = mix_distance(orig, inkc, bcol, fB)
    bandmix = (d_mix < 10.0) & (t_band >= 0.12)  # a blend of the old band into the skin (fringe, faded streak)
    oddB = (np.abs(orig - fB).max(-1) > np.maximum(22.0, 0.14 * (fB @ LUMA))) & (is_bandlike(o32) | inkish | greyer | bandmix)
    cleanB &= ~(near_in & oddB)
    # skin features next to the line (tan stripes, highlights, freckle edges) are kept: inside pixels deeper than
    # the old ink that are neither old-line material (a mix of ink / band / fill, within 12) nor band-like / inky
    w_o = np.asarray(O.get("w_raw", np.full(len(Qo), np.nan)), float)
    w_o = np.where(np.isfinite(w_o), w_o, np.nanmedian(w_o) if np.isfinite(w_o).any() else 3.0)
    if mode == "edge":
        deeper = doR_ > w_o[koR_] + 0.5
    else:
        deeper = doR_ > 0.5 * w_o[koR_] + 0.5
    feature = deeper & ~beyond.reshape(rh, rw) & (d_mix > 12.0) & ~is_bandlike(o32) & ~inkish & ~greyer
    cleanB |= feature
    if mode == "edge":
        near_out = (doR_ <= -tco[koR_]) & (doR_ > -tco[koR_] - 2.5) & ~beyond.reshape(rh, rw) & out_bg[koR_]
        yy_, xx_ = np.mgrid[y0:y1, x0:x1]
        oddA = (np.abs(orig - bgm[yy_, xx_]).max(-1) > 4.5)
        cleanA &= ~(near_out & oddA)
    # side colours
    doR = do.reshape(rh, rw)
    koR = ko.reshape(rh, rw)
    depthB = np.clip(doR - (tci[koR] + 0.5), -12, 0)
    colB = fillB[koR] + 0.5 * slopeB[koR] * depthB[..., None]
    lo_c = np.minimum(fillB[koR], fillB[koR] + 4 * slopeB[koR]) - 6
    hi_c = np.maximum(fillB[koR], fillB[koR] + 4 * slopeB[koR]) + 6
    colB = np.clip(colB, lo_c, hi_c)
    colB = np.where(cleanB[..., None], orig, colB)
    if mode == "edge":
        yy, xx = np.mgrid[y0:y1, x0:x1]
        bgc = bg_fill(bgm, noise, yy, xx, seed=seed).astype(np.float64)
        depthA = np.clip(-doR - (tco[koR] + 0.5), -12, 0)
        altA = np.clip(fillA[koR] + 0.5 * slopeA[koR] * depthA[..., None], 0, 255)
        colA = np.where(out_bg[koR][..., None], bgc, altA)
    else:
        depthA = np.clip(-doR - (tco[koR] + 0.5), -12, 0)
        colA = fillA[koR] + 0.5 * slopeA[koR] * depthA[..., None]
        loA = np.minimum(fillA[koR], fillA[koR] + 4 * slopeA[koR]) - 6
        hiA = np.maximum(fillA[koR], fillA[koR] + 4 * slopeA[koR]) + 6
        colA = np.clip(colA, loA, hiA)
    colA = np.where(cleanA[..., None], orig, colA)
    # band colour at each pixel: nearest dense sample of the new curve
    tot = f0 + f1 + f2 + f3
    ink_arr_ = np.asarray(spec.get("ink_arr", np.tile(ink_col, (len(Z), 1))), float)
    inkpix = ink_arr_[np.clip(ni[kp], 0, len(ink_arr_) - 1)].reshape(rh, rw, 3)
    comp = (f0[..., None] * colA + f1[..., None] * inkpix + f2[..., None] * bcol + f3[..., None] * colB) / np.maximum(tot, 1e-9)[..., None]
    unchanged = ((f0 >= 1 - 1e-9) & cleanA) | ((f3 >= 1 - 1e-9) & cleanB)
    # texture crossfade at cut ends: band / fill pixels fade from the original to the new render over `xfade` px of
    # arc length, so the old band's texture (streaks, grain) does not stop at a hard seam. Ink pixels (old or new)
    # are never blended, so no ghost line can appear.
    xf = float(spec.get("xfade", 0) or 0)
    if xf > 0 and not spec["closed"] and vd.any():
        vidx = np.nonzero(vd)[0]
        spix = sd[np.clip(kp, 0, len(sd) - 1)].reshape(rh, rw)
        alpha = np.ones((rh, rw))
        if ends[0] == "cut":
            alpha = np.minimum(alpha, smoothstep(np.clip((spix - sd[vidx[0]]) / xf, 0, 1)))
        if ends[1] == "cut":
            alpha = np.minimum(alpha, smoothstep(np.clip((sd[vidx[-1]] - spix) / xf, 0, 1)))
        Lo_ = luma(orig.astype(np.float32))
        blend = (alpha < 1) & (f1 / np.maximum(tot, 1e-9) < 0.2) & (Lo_ >= EDGE_LEVEL)
        comp = np.where(blend[..., None], alpha[..., None] * comp + (1 - alpha[..., None]) * orig, comp)
    # junction strokes: original ink that reaches into the zone from the inside (toe / finger / fold lines)
    # is kept where the new line leaves it inside the figure; the artist re-inks it in center mode if needed
    Lo = luma(orig.astype(np.float32))
    if mode == "edge":
        foreign = (Lo < 120) & (doR > w_o[koR] + 1.0) & ~cleanB
    else:
        foreign = (Lo < 120) & (np.abs(doR) > 0.5 * w_o[koR] + 1.5) & ~cleanB & ~cleanA
    if foreign.any():
        lab, n = ndi.label(foreign, structure=np.ones((3, 3)))
        # only strokes, not leftover blobs of the old line: they must reach >= 2.5 px beyond the old line
        deep = (doR > w_o[koR] + 2.5) if mode == "edge" else (np.abs(doR) > 0.5 * w_o[koR] + 2.5)
        ok = np.zeros(n + 1, bool)
        ok[np.unique(lab[foreign & deep])] = True
        ok[0] = False
        foreign = ok[lab]
        # follow each stroke on through the old line's territory so it still meets the new line
        dark = Lo < 120
        for _ in range(4):
            foreign = foreign | (ndi.binary_dilation(foreign, structure=np.ones((3, 3))) & dark)
        keep = ndi.binary_dilation(foreign, structure=np.ones((3, 3))) & (Lo < 200)
        keep &= (f2 + f3) >= 0.5
        # front patch: never keep old pixels inside the new band (the band is painted over old strokes / smears),
        # drop tiny "strokes" (smear bits), and honour no-keep boxes
        if not spec.get("keep_band", False):
            keep &= f2 < 0.05
        mn = int(spec.get("keep_min", 0) or 0)
        if mn > 0 and keep.any():
            lk, nk = ndi.label(keep, structure=np.ones((3, 3)))
            sz = ndi.sum(keep, lk, np.arange(1, nk + 1))
            okk = np.zeros(nk + 1, bool)
            okk[1:] = sz >= mn
            keep = okk[lk]
        for bx in spec.get("nokeep", []) or []:
            bx0, by0, bx1, by1 = [int(v) for v in bx]
            keep[max(0, by0 - y0):max(0, by1 - y0), max(0, bx0 - x0):max(0, bx1 - x0)] = False
        unchanged |= keep
    # front patch: strokes that join the line from the OUTSIDE (hair strand lines, hair-piece strands, glove or
    # cloth edges) are kept where the new render leaves them outside the new line
    if spec.get("keepA", True):
        fA = (Lo < 120) & (doR < -1.0) & ~cleanA
        if fA.any():
            labA, nA = ndi.label(fA, structure=np.ones((3, 3)))
            deepA = doR < -2.5
            okA = np.zeros(nA + 1, bool)
            okA[np.unique(labA[fA & deepA])] = True
            okA[0] = False
            szA = ndi.sum(fA, labA, np.arange(1, nA + 1))
            okA[1:] &= szA >= int(spec.get("keepA_min", 30))
            fA = okA[labA]
            darkA = Lo < 120
            for _ in range(4):
                fA = fA | (ndi.binary_dilation(fA, structure=np.ones((3, 3))) & darkA & (doR < 0.5))
            keepA_ = ndi.binary_dilation(fA, structure=np.ones((3, 3))) & (Lo < 200)
            keepA_ &= f0 >= 0.5
            unchanged |= keepA_
    zone = (finr >= 1 - 1e-9) & ~unchanged
    out = img.copy()
    roi = out[y0:y1, x0:x1]
    roi[zone] = comp[zone]
    out[y0:y1, x0:x1] = roi
    out = np.clip(np.rint(out), 0, 255)
    if protect is not None:
        out[protect] = img[protect]
    change = (out != np.rint(img)).any(-1)
    return out.astype(np.float32), change, (x0, y0, x1, y1)


# ============================================================================ visual outputs
def debug_overlay(img, spec, roi, path, scale=4):
    x0, y0, x1, y1 = roi
    tile = Image.fromarray(to_u8(img[y0:y1, x0:x1])).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    d = ImageDraw.Draw(tile)
    tr = lambda p: ((p[0] - x0 + 0.5) * scale, (p[1] - y0 + 0.5) * scale)
    Q = np.asarray(spec["orig"]["Q"])
    Z = np.asarray(spec["curve"])
    d.line([tr(p) for p in Q], fill=(255, 0, 0), width=1)
    d.line([tr(p) for p in Z], fill=(0, 220, 0), width=1)
    for c in spec["ctrl"]:
        p = tr(c[:2])
        col = (255, 0, 255) if c[4] else ((255, 210, 0) if c[5] else (140, 140, 140))
        d.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=col)
    v = np.nonzero(np.asarray(spec["valid"]))[0]
    if len(v):
        p = tr(Z[v[0]])
        d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], outline=(0, 160, 0), width=2)
        p = tr(Z[v[-1]])
        d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], outline=(220, 0, 0), width=2)
    tile.save(path)


def before_after(img, out, change, roi, path, scale=3):
    x0, y0, x1, y1 = roi
    pad = 6
    box = (max(0, x0 - pad), max(0, y0 - pad), min(img.shape[1], x1 + pad), min(img.shape[0], y1 + pad))
    ch = np.zeros_like(img)
    ch[change] = (255, 0, 255)
    ch[~change] = img[~change] * 0.35 + 160
    row = labelled_row([crop_up(img, box, scale), crop_up(out, box, scale), crop_up(ch, box, scale)],
                       ["before (base)", "after", "change mask"])
    row.save(path)


# ============================================================================ CLI
def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="reink")
    ap.add_argument("--box", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"))
    ap.add_argument("--poly")
    ap.add_argument("--contours")
    ap.add_argument("--contour-id")
    ap.add_argument("--range", nargs=2, type=int)
    ap.add_argument("--from-json")
    ap.add_argument("--pick")
    ap.add_argument("--mode", choices=["edge", "center"], default=None)
    ap.add_argument("--smooth", type=float, default=28.0)
    ap.add_argument("--robust", type=float, default=0.8)
    ap.add_argument("--ramp", type=float, default=12.0, help="px over which the curve blends back to the original at cut ends")
    ap.add_argument("--width-ramp", type=float, default=24.0, help="min px over which width / band blend back to the original at cut ends")
    ap.add_argument("--sharpen", type=float, default=1.0,
                    help="ink edge anti-aliasing steepness: 1.0 = exact 4x box coverage, 1.2 = 20%% steeper ramp")
    ap.add_argument("--xfade", type=float, default=10.0, help="px of texture crossfade (band / fill only, never ink) at cut ends; 0 = off")
    ap.add_argument("--corner", action="append")
    ap.add_argument("--guide", action="append")
    ap.add_argument("--nudge", action="append")
    ap.add_argument("--push", action="append")
    ap.add_argument("--width-smooth", type=float, default=70.0)
    ap.add_argument("--width-scale", type=float, default=1.0)
    ap.add_argument("--width-target", type=float)
    ap.add_argument("--trace")
    ap.add_argument("--trace-out")
    ap.add_argument("--trace-r", type=float)
    ap.add_argument("--trace-wtol", type=float)
    ap.add_argument("--trace-dtol", type=float)
    ap.add_argument("--trace-ctx", type=int)
    ap.add_argument("--trace-ends")
    ap.add_argument("--width-at", action="append")
    ap.add_argument("--band-at", action="append")
    ap.add_argument("--width-min", type=float)
    ap.add_argument("--width-max", type=float)
    ap.add_argument("--curve-weight", type=float, default=0.10)
    ap.add_argument("--taper-start", type=float)
    ap.add_argument("--taper-end", type=float)
    ap.add_argument("--taper-at", action="append")
    ap.add_argument("--tip", type=float, default=0.6)
    ap.add_argument("--band", choices=["auto", "on", "off", "full"], default="auto")
    ap.add_argument("--band-width", type=float)
    ap.add_argument("--band-color")
    ap.add_argument("--band-soft", type=float)
    ap.add_argument("--ink-color")
    ap.add_argument("--protect", action="append")
    ap.add_argument("--accumulate", help="previous change mask to OR into this run's change mask")
    ap.add_argument("--ss", type=int, default=4)
    ap.add_argument("--dry", action="store_true", help="extract + curves json + debug only, no composite")
    return ap


def run(argv=None):
    a = build_parser().parse_args(argv)
    img = load_rgb(a.base)
    os.makedirs(a.out, exist_ok=True)
    bgm, _, noise = background_model(img)
    protect = None
    for p in (a.protect or []):
        m = load_mask(p, img.shape)
        protect = m if protect is None else (protect | m)
    if a.from_json:
        J = load_json(a.from_json)
        spec = spec_apply_ctrl_edits(J)
        if spec is None:  # control points added / removed or corners changed: rebuild the dense curve from them
            spec = dict(J)
            spec["curve_old"] = J["curve"]
            spec = spec_from_ctrl(spec)
        for key in ("orig",):
            spec[key] = {k: np.asarray(v) for k, v in J[key].items()}
        spec["ink_col"] = np.asarray(J["ink_col"])
    else:
        sel, pick, mode_hint = selection_mask(img.shape, a)
        mode = a.mode or mode_hint or "edge"
        spec = build_spec(img, bgm, noise, a, sel, pick, mode)
    if a.dry:
        out, change, roi = img, np.zeros(img.shape[:2], bool), None
    else:
        out, change, roi = render(img, bgm, noise, spec, protect, ss=a.ss)
    if roi is None:
        Z = np.asarray(spec["curve"])
        roi = (int(Z[:, 0].min()) - 20, int(Z[:, 1].min()) - 20, int(Z[:, 0].max()) + 20, int(Z[:, 1].max()) + 20)
        roi = (max(0, roi[0]), max(0, roi[1]), min(img.shape[1], roi[2]), min(img.shape[0], roi[3]))
    if a.accumulate and os.path.exists(a.accumulate):
        change = change | load_mask(a.accumulate, img.shape)
    base = os.path.join(a.out, a.name)
    if not a.dry:
        save_rgb(base + "_result.png", out)
        save_mask(base + "_change.png", change)
        before_after(img, out, change, roi, base + "_ba3x.png")
    debug_overlay(out if not a.dry else img, spec, roi, base + "_debug4x.png")
    js = {k: v for k, v in spec.items() if k not in ("curve_old",)}
    js["base"] = os.path.abspath(a.base)
    js["roi"] = list(roi)
    js["changed_px"] = int(change.sum())
    save_json(base + "_curves.json", js)
    st = spec.get("stats", {})
    print(f"[{a.name}] mode={spec['mode']} ends={spec['ends']} roi={roi} changed={int(change.sum())} px "
          f"w_raw_med={st.get('w_raw_med', float('nan')):.2f} w_new_med={st.get('w_new_med', float('nan')):.2f} "
          f"band={st.get('band_target', 0):.2f} halo_frac={st.get('halo_frac', 0):.2f} max_shift={st.get('max_shift', 0):.2f}")
    return out, change, spec


if __name__ == "__main__":
    run()
