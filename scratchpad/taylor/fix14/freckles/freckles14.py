#!/usr/bin/env python3
"""freckles14: one shared, calibrated freckle tool for Taylor's turnaround (spec section 8, v14).

Pipeline (all deterministic for a given seed):
    erase_dots      remove old freckles / specks in a region, keep the skin shading (no smudge)
    density_field   smooth map of expected dots per 50x50 px from simple anatomical inputs
    sample_dots     clumped point process (clusters + loose dots + gaps), calibrated sizes and tones
    render          soft supersampled dots multiplied onto the skin (full on pale, ~50% on tan)
    stats           counts, per-50x50 density, NN distances, Clark-Evans, line hugging, stencil checks
    apply_pair      one dot field onto a clothed and a bare image so they match where skin shows in both
    build_view      read maps/<view>.json -> masks, density maps, dots for every area of a view

Only numpy, PIL and cv2. See README.md for the calibration targets and usage.
"""
from __future__ import annotations

import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------------------------
# Calibration (turnaround scale, ~2300 px crown to sole). Values come from calibration.json
# (write_calibration.py, from calibrate.py's comic measurements); these defaults are the same numbers
# so the module works standalone.
# ----------------------------------------------------------------------------------------------
CAL = {
    # dot size = visible (half-maximum) diameter in px at turnaround scale
    "size_median": 2.05,
    "size_sigma_log": 0.28,
    "size_min": 1.25,
    "size_max": 3.6,
    "size_density_gain": 0.10,     # dense areas get slightly larger dots (as in the comic)
    # tone: multiplier colour at full strength (core / skin) and spread
    # (v14b: matched to the comic's per-pixel darkening distribution and per-dot contrast at
    #  turnaround scale; v14a's dots were ~1.5x too strong on pale skin, see calibration.md)
    "mult_dark": [0.745, 0.6685, 0.6218],   # darkest cores on pale skin, full coverage
    "mult_typ": [0.8667, 0.8264, 0.8016],   # typical cores
    "mult_faint": [0.9367, 0.9175, 0.9037], # faint specks
    "tone_mix": [0.22, 0.40, 0.38],     # share of dark / typical / faint dots
    "faint_size_factor": 0.82,          # faint specks are this much smaller
    "tan_strength": 0.9,               # darkening on tan relative to pale (comic: the same core/skin ratio,
    #                                    0.9-1.0; tan skin is darker, so the contrast is ~0.8 of pale)
    # stamp softness: Gaussian sigma (px) of the edge; small dots get a wider one so that no dot ever
    # renders as an isolated one-pixel square
    "stamp_blur": 0.45,
    "stamp_blur_small": 0.62,
    "stamp_small_d": 1.6,
    # clumping
    "loose_frac": 0.35,                # share of loose (unclustered) dots where the field is sparse
    "loose_frac_dense": 0.80,          # ... and at the field's peak (the comic stipple is ~random there)
    "cluster_mean": 3.2,               # mean dots per cluster
    "cluster_sigma": [1.8, 4.2],       # cluster spread (px), drawn per cluster
    "min_sep_factor": 0.85,            # centres closer than this * (r1+r2) are rejected (no stacking)
    # density defaults (field dots per 50x50 px); every area in maps/<view>.json sets its own
    "butt_peak": 62.0,
    "butt_floor": 1.6,
    "shoulder_peak": 11.0,
    "shoulder_floor": 2.6,
    # keep-out
    "clear_px": 2.0,                   # dots stay this far from ink, cleft, fold, outline, hair (bare lines)
    "clothing_sliver_frac": 0.4,       # garments occlude dots (cut at the hem, as in the comic); a dot of
    #                                    which less than this share would show is tucked fully under
}

# Per-kind defaults of density_field() and sample_dots(). maps/<view>.json areas override single keys.
# These ARE the calibrated area parameters (make_views.py imports them), so density_field(kind=...)
# called without overrides gives the calibrated field.
BUTT_PARAMS = dict(peak=140.0, floor=2.0, falloff=46.0, shape_p=2.2, falloff_jitter=0.25,
                   warp_px=14.0, warp_scale=60.0, warp_px2=7.0, warp_scale2=24.0,
                   noise_amp=0.30, noise_scale=40.0, extent_fade=26.0,
                   fold_gap=8.0, fold_fade=16.0, cleft_fade=75.0, cleft_min=0.42)
SHOULDER_PARAMS = dict(peak=10.0, floor=1.2, falloff=60.0, shape_p=1.6, falloff_jitter=0.30,
                       warp_px=14.0, warp_scale=45.0, warp_px2=6.0, warp_scale2=20.0,
                       noise_amp=0.45, noise_scale=36.0, extent_fade=24.0,
                       fold_gap=8.0, fold_fade=16.0, cleft_fade=70.0, cleft_min=0.45)
KIND_PARAMS = dict(butt=BUTT_PARAMS, shoulder=SHOULDER_PARAMS)
# sampling overrides per kind (None = CAL). A light dusting: mostly loose dots, small and wide clusters
# (patchy at a larger scale, no touching blobs), few dark dots.
BUTT_SAMPLE = dict()
SHOULDER_SAMPLE = dict(loose_frac=0.6, loose_frac_dense=0.6, cluster_mean=2.0, cluster_sigma=[3.0, 7.0],
                       max_cluster=3, tone_mix=[0.12, 0.48, 0.40])
KIND_SAMPLE = dict(butt=BUTT_SAMPLE, shoulder=SHOULDER_SAMPLE)
TOOL_VERSION = "14b"


def _load_cal():
    """calibration.json["tool_params"] overrides CAL, but only when it was written for this tool
    version (a stale file from an older version is ignored instead of silently mixing parameters)."""
    p = os.path.join(HERE, "calibration.json")
    if os.path.exists(p):
        try:
            with open(p) as f:
                j = json.load(f)
            if j.get("tool_version") != TOOL_VERSION:
                return
            for k, v in j.get("tool_params", {}).items():
                CAL[k] = v
        except Exception:
            pass


_load_cal()

WIN = 50.0            # density unit: dots per WIN x WIN px
WIN_AREA = WIN * WIN


# ----------------------------------------------------------------------------------------------
# basic helpers
# ----------------------------------------------------------------------------------------------
def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB")).copy()


def save_rgb(arr, path):
    Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8)).save(path)


def lum(img):
    a = img[..., :3].astype(np.float32)
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def disk(r):
    r = int(r)
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def poly_mask(shape, pts, value=True):
    m = np.zeros(shape[:2], np.uint8)
    if pts is not None and len(pts) >= 3:
        cv2.fillPoly(m, [np.round(np.asarray(pts, np.float64) * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    return m.astype(bool) if value else m


def polyline_mask(shape, pts, width=1.0):
    """Rasterise a polyline; pts = [(x,y)] or [(x,y,halfwidth)] (tapered capsule)."""
    m = np.zeros(shape[:2], np.uint8)
    P = [tuple(p) for p in pts]
    for i, p in enumerate(P):
        w = p[2] if len(p) > 2 else width / 2.0
        cv2.circle(m, (int(round(p[0] * 16)), int(round(p[1] * 16))), int(round(max(w, 0.5) * 16)), 1, -1, cv2.LINE_8, 4)
        if i + 1 < len(P):
            q = P[i + 1]
            wq = q[2] if len(q) > 2 else width / 2.0
            d = np.array([q[0] - p[0], q[1] - p[1]], np.float64)
            n = np.linalg.norm(d)
            if n < 1e-6:
                continue
            nv = np.array([-d[1], d[0]]) / n
            quad = np.array([
                [p[0] + nv[0] * w, p[1] + nv[1] * w], [q[0] + nv[0] * wq, q[1] + nv[1] * wq],
                [q[0] - nv[0] * wq, q[1] - nv[1] * wq], [p[0] - nv[0] * w, p[1] - nv[1] * w]])
            cv2.fillPoly(m, [np.round(quad * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
    return m.astype(bool)


def edt(mask_zero_where):
    """Distance (px) from every pixel to the nearest pixel where `mask_zero_where` is True."""
    src = np.where(mask_zero_where, 0, 1).astype(np.uint8)
    if src.min() == 1:
        return np.full(src.shape, 1e6, np.float32)
    return cv2.distanceTransform(src, cv2.DIST_L2, 5)


def dist_to_polyline(shape, pts):
    return edt(polyline_mask(shape, pts, 1.0))


# ----------------------------------------------------------------------------------------------
# deterministic smooth noise
# ----------------------------------------------------------------------------------------------
def value_noise(shape, scale, seed, octaves=3, persistence=0.5):
    """Smooth fractal value noise, roughly in [-1, 1], features ~`scale` px. Deterministic."""
    H, W = shape[:2]
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    amp, tot, s = 1.0, 0.0, float(scale)
    for _ in range(octaves):
        gh, gw = int(math.ceil(H / s)) + 3, int(math.ceil(W / s)) + 3
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        up = cv2.resize(g, (int(gw * s), int(gh * s)), interpolation=cv2.INTER_CUBIC)
        oy, ox = rng.integers(0, max(1, int(s))), rng.integers(0, max(1, int(s)))
        out += amp * up[oy:oy + H, ox:ox + W]
        tot += amp
        amp *= persistence
        s /= 2.0
        if s < 2:
            break
    out /= tot
    sd = out.std() + 1e-6
    return np.clip(out / (2.2 * sd), -1.5, 1.5)


# ----------------------------------------------------------------------------------------------
# skin / ink / tan masks for the turnaround art
# ----------------------------------------------------------------------------------------------
def skin_mask(img):
    """Skin colours (pale or tan). Excludes ink, the blue-grey rim band, denim, the white/red shirt,
    gloves and the grey background. Blonde hair is NOT reliably excluded: use the area polygons."""
    a = img[..., :3].astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = lum(a)
    m = (R - B > 22) & (R >= G) & (G >= B - 4) & (L > 95) & (G / np.maximum(R, 1) > 0.45)
    m &= ~((G / np.maximum(R, 1) > 0.905) & (B / np.maximum(R, 1) < 0.80))   # straw-yellow hair cores
    return m


def fill_small_holes(mask, max_area=80, img=None, max_lum=150):
    """Add enclosed non-mask specks of at most max_area px (e.g. dark freckle cores inside skin).
    With `img`, only DARK specks (mean luminance < max_lum) are added, so pieces of the light
    blue-grey rim band are never taken for skin."""
    inv = (~mask.astype(bool)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    small = np.zeros(n, bool)
    small[1:] = st[1:, 4] <= max_area
    if img is not None:
        Ls = lum(img)
        cnt = np.maximum(np.bincount(lab.ravel(), minlength=n), 1)
        meanL = np.bincount(lab.ravel(), Ls.ravel(), n) / cnt
        small &= meanL < max_lum
    H, W = mask.shape
    touches = (st[:, 0] == 0) | (st[:, 1] == 0) | (st[:, 0] + st[:, 2] >= W) | (st[:, 1] + st[:, 3] >= H)
    small &= ~touches
    return mask.astype(bool) | small[lab]


def tan_map(img, skin=None, sigma=0.8):
    """Soft tan-ness in [0,1] (1 = tanned skin, 0 = untanned pale) from the skin's hue.
    Pale skin is less saturated and more yellow (spec 7: G/R ~0.83, tan G/R ~0.66)."""
    a = img[..., :3].astype(np.float32)
    k = disk(3)
    cl = np.dstack([cv2.morphologyEx(a[..., c], cv2.MORPH_CLOSE, k) for c in range(3)])  # ignore dots
    gr = cl[..., 1] / np.maximum(cl[..., 0], 1)
    br = cl[..., 2] / np.maximum(cl[..., 0], 1)
    s = 0.5 * (gr + br)                          # pale ~0.78, tan ~0.60
    t = 1.0 - smoothstep(0.655, 0.715, s)
    if sigma > 0:
        t = cv2.GaussianBlur(t.astype(np.float32), (0, 0), sigma)
    if skin is not None:
        t = np.where(skin, t, 0)
    return t.astype(np.float32)


def _component_shape(lab, n):
    """Per component: major axis length (px) and major/minor ratio from second moments."""
    ys, xs = np.nonzero(lab)
    ids = lab[ys, xs]
    cnt = np.bincount(ids, minlength=n).astype(np.float64)
    cnt[cnt == 0] = 1
    mx = np.bincount(ids, xs, n) / cnt
    my = np.bincount(ids, ys, n) / cnt
    dx, dy = xs - mx[ids], ys - my[ids]
    sxx = np.bincount(ids, dx * dx, n) / cnt + 1 / 12.0
    syy = np.bincount(ids, dy * dy, n) / cnt + 1 / 12.0
    sxy = np.bincount(ids, dx * dy, n) / cnt
    tr, det = sxx + syy, sxx * syy - sxy ** 2
    disc = np.sqrt(np.maximum(tr * tr / 4 - det, 0))
    l1, l2 = tr / 2 + disc, np.maximum(tr / 2 - disc, 1e-6)
    return 4 * np.sqrt(l1), np.sqrt(l1 / l2)


def _dotness(L, mask=None, length=9, ndir=8):
    """Isotropic darkness: min over `ndir` directions of (median of a `length`-px line through the
    pixel - L). A dot is darker than its surroundings along every direction; a line is not along
    its own direction. Computed only inside the bounding box of `mask`."""
    H, W = L.shape
    out = np.zeros((H, W), np.float32)
    if mask is not None:
        ys, xs = np.nonzero(mask)
        if len(ys) == 0:
            return out
        pad = length
        y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
        x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    else:
        y0, y1, x0, x1 = 0, H, 0, W
    A = L[y0:y1, x0:x1].astype(np.float32)
    h = length // 2
    Ap = cv2.copyMakeBorder(A, h, h, h, h, cv2.BORDER_REPLICATE)
    best = None
    for k in range(ndir):
        a = math.pi * k / ndir
        offs = [(int(round(t * math.sin(a))), int(round(t * math.cos(a)))) for t in range(-h, h + 1)]
        stack = np.stack([Ap[h + dy:h + dy + A.shape[0], h + dx:h + dx + A.shape[1]] for dy, dx in offs], 0)
        d = np.median(stack, 0) - A
        best = d if best is None else np.minimum(best, d)
    out[y0:y1, x0:x1] = best
    return out


def line_mask(img, region=None, ink_thresh=100, tophat_r=4, min_dark=8, return_parts=False):
    """Ink and drawn lines (outlines, cleft, folds, hems, soft shading strokes): connected dark
    features (very dark, or darker than their surroundings by min_dark) that are long or elongated.
    Small compact blobs and clumps of a few dots (freckles, specks), however dark, are NOT lines."""
    L = lum(img)
    Lu = np.clip(np.round(L), 0, 255).astype(np.uint8)
    th = cv2.medianBlur(Lu, 2 * tophat_r + 3).astype(np.float32) - L   # darker than surroundings;
    cand = ((th > min_dark) | (L < ink_thresh)).astype(np.uint8)        # a median keeps step edges
    if region is not None:
        cand &= cv2.dilate(region.astype(np.uint8), disk(16))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
    length, ratio = _component_shape(lab, n)
    keep = (length >= 13) | ((length >= 7) & (ratio >= 2.8)) | (st[:, 4] > 70)
    keep[0] = False
    lines = keep[lab]
    # soft pencil/shading strokes: long, thin, low-contrast components
    soft = (th > 3.5).astype(np.uint8)
    if region is not None:
        soft &= cv2.dilate(region.astype(np.uint8), disk(16))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(soft, 8)
    length2, ratio2 = _component_shape(lab2, n2)
    cnt2 = np.maximum(np.bincount(lab2.ravel(), minlength=n2), 1)
    mean_th = np.bincount(lab2.ravel(), th.ravel(), n2) / cnt2
    keep2 = (length2 >= 22) & (ratio2 >= 3.5) & (mean_th >= 6.0)
    keep2[0] = False
    softm = keep2[lab2]
    if softm.any():
        # a freckle sitting on a soft stroke is not part of the stroke: drop strong compact spikes
        med = np.zeros(n2, np.float32)
        for i in np.nonzero(keep2)[0]:
            med[i] = np.median(th[lab2 == i])
        mc = med[lab2]
        spike = softm & (th > np.maximum(2.5 * mc, mc + 18.0))
        if spike.any():
            ns, labs, sts, _ = cv2.connectedComponentsWithStats(spike.astype(np.uint8), 8)
            small = np.zeros(ns, bool)
            small[1:] = (sts[1:, 4] <= 30) & (np.maximum(sts[1:, 2], sts[1:, 3]) <= 8)
            sp = cv2.dilate(small[labs].astype(np.uint8), disk(1)).astype(bool) & (th > mc + 4.0)
            softm = softm & np.logical_not(sp)
    # a freckle touching a line's soft edge or a shading band is not part of the line: remove small
    # isotropic dark spikes (dark along every direction) from both masks
    allm = lines | softm
    if allm.any():
        dn = _dotness(L, allm)
        spike = allm & (dn > np.maximum(12.0, 0.55 * th)) & (L >= ink_thresh * 0.6)
        if spike.any():
            ns, labs, sts, _ = cv2.connectedComponentsWithStats(spike.astype(np.uint8), 8)
            small = np.zeros(ns, bool)
            small[1:] = (sts[1:, 4] <= 30) & (np.maximum(sts[1:, 2], sts[1:, 3]) <= 7)
            sp = cv2.dilate(small[labs].astype(np.uint8), disk(1)).astype(bool) & (dn > 5.0)
            lines = lines & np.logical_not(sp)
            softm = softm & np.logical_not(sp)
    if return_parts:
        return lines, softm & np.logical_not(lines)
    return lines | softm


# ----------------------------------------------------------------------------------------------
# detection (used for calibration, for erasing and for checking renders)
# ----------------------------------------------------------------------------------------------
def detect_dots(img, mask, min_contrast=10.0, max_d=7.0, bg_r=None, exclude=None, pre_blur=0.0,
                return_maps=False):
    """Find small dark dots inside `mask`.

    Contrast is measured against a median-filtered background (the skin with the dots filtered out;
    the median keeps tan-line steps). `pre_blur` (sigma px) suppresses paper/JPEG grain on comic scans.
    Returns a list of dicts with x, y (centroid), d (half-maximum diameter, px), contrast (peak
    luminance drop), mass (sum of luminance drop), core (mean RGB of the darkest 30% of the dot's
    pixels), bg (RGB of the background there), area (px above the detection threshold).
    """
    if bg_r is None:
        bg_r = int(math.ceil(max_d)) + 1
    k = 2 * bg_r + 1
    # work on the mask's bounding box (+ the filter reach): same result, much faster
    ys_, xs_ = np.nonzero(mask)
    if len(ys_) == 0:
        return ([], dict(dark=None, bgL=None, lab=None)) if return_maps else []
    if not return_maps:
        pad = k + 4 + int(math.ceil(3 * pre_blur))
        H0, W0 = mask.shape[:2]
        y0_, y1_ = max(0, ys_.min() - pad), min(H0, ys_.max() + pad + 1)
        x0_, x1_ = max(0, xs_.min() - pad), min(W0, xs_.max() + pad + 1)
        if (y1_ - y0_) * (x1_ - x0_) < 0.8 * H0 * W0:
            sub = detect_dots(img[y0_:y1_, x0_:x1_], mask[y0_:y1_, x0_:x1_], min_contrast, max_d, bg_r,
                              None if exclude is None else exclude[y0_:y1_, x0_:x1_], pre_blur)
            for d in sub:
                d["x"] += x0_
                d["y"] += y0_
            return sub
    a = img[..., :3].astype(np.float32)
    L = lum(a)
    if pre_blur > 0:
        L = cv2.GaussianBlur(L, (0, 0), pre_blur)
    Lu = np.clip(np.round(L), 0, 255).astype(np.uint8)
    bgL = cv2.medianBlur(Lu, k).astype(np.float32)
    dark = bgL - L
    lo = max(3.0, 0.5 * min_contrast)
    cand = (dark > lo) & mask
    if exclude is not None:
        cand &= ~exclude
    n, lab, st, cen = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
    au = np.clip(a, 0, 255).astype(np.uint8)
    bgc = np.dstack([cv2.medianBlur(np.ascontiguousarray(au[..., c]), k) for c in range(3)]).astype(np.float32)
    dots = []
    for i in range(1, n):
        x0, y0, w, h, ar = st[i]
        if max(w, h) > max_d * 1.8 + 2 or ar > (max_d * 1.2) ** 2:
            continue
        sl = (slice(y0, y0 + h), slice(x0, x0 + w))
        m = lab[sl] == i
        dv = dark[sl][m]
        pk = float(dv.max())
        if pk < min_contrast:
            continue
        half = dv >= 0.5 * pk
        d = 2.0 * math.sqrt(half.sum() / math.pi)
        if max(w, h) >= 5 and max(w, h) > 3.0 * max(1, min(w, h)):
            continue                      # a stroke, not a dot
        ys, xs = np.nonzero(m)
        wts = np.maximum(dv, 1e-3)
        cx = float((xs * wts).sum() / wts.sum()) + x0
        cy = float((ys * wts).sum() / wts.sum()) + y0
        order = np.argsort(-dv)
        k_core = max(1, int(math.ceil(0.3 * len(dv))))
        pix = a[sl][m][order[:k_core]]
        bgp = bgc[sl][m][order[:k_core]]
        dots.append(dict(x=cx, y=cy, d=d, contrast=pk, mass=float(dv.sum()), area=int(ar),
                         core=pix.mean(0).tolist(), bg=bgp.mean(0).tolist()))
    if return_maps:
        return dots, dict(dark=dark, bgL=bgL, lab=lab)
    return dots


# ----------------------------------------------------------------------------------------------
# erase
# ----------------------------------------------------------------------------------------------
def _harmonic_fill(R, hole, iters=300):
    """Fill R inside `hole` with a membrane (Laplace) interpolation of its surroundings."""
    if not hole.any():
        return R
    ys, xs = np.nonzero(hole)
    y0, y1 = max(0, ys.min() - 3), min(R.shape[0], ys.max() + 4)
    x0, x1 = max(0, xs.min() - 3), min(R.shape[1], xs.max() + 4)
    sub = R[y0:y1, x0:x1].copy()
    hm = hole[y0:y1, x0:x1]
    # initialise with a normalized-convolution guess
    known = (~hm).astype(np.float32)
    for c in range(sub.shape[2]):
        num = cv2.GaussianBlur(sub[..., c] * known, (0, 0), 2.0)
        den = cv2.GaussianBlur(known, (0, 0), 2.0)
        sub[..., c] = np.where(hm, num / np.maximum(den, 1e-4), sub[..., c])
    kern = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], np.float32)
    for _ in range(iters):
        for c in range(sub.shape[2]):
            sm = cv2.filter2D(sub[..., c], -1, kern, borderType=cv2.BORDER_REPLICATE)
            sub[..., c] = np.where(hm, sm, sub[..., c])
    out = R.copy()
    out[y0:y1, x0:x1] = sub
    return out


def erase_dots(img, region_mask, protect_mask=None, min_contrast=6.0, max_d=7.0, grow=1, seed=0,
               passes=3, return_dots=False):
    """Remove small dark dots (old freckles, specks) inside `region_mask`.

    The fill is the morphological closing of the skin (keeps tan-line steps and cel-shading edges)
    plus a harmonic interpolation of the local residual (no seam, no bright halo), plus a trace of the
    surrounding grain. Ink lines are never changed: dots whose darkest pixel touches a line are left
    alone, and line pixels are protected. Returns (clean_img uint8, removed_mask bool).
    """
    out = img[..., :3].astype(np.float32).copy()
    region = region_mask.astype(bool)
    removed = np.zeros(region.shape, bool)
    rng = np.random.default_rng(seed)
    found_all = []
    for p in range(passes):
        hard, softl = line_mask(out.astype(np.uint8), region, return_parts=True)
        lines = hard | softl
        prot = lines.copy()
        if protect_mask is not None:
            prot |= protect_mask.astype(bool)
        L = lum(out)
        bg_r = max(3, int(math.ceil(max_d * 0.75)) + 1)
        ksz = 2 * bg_r + 1
        k = disk(bg_r)
        # background = median (keeps tan-line steps and shading edges, drops dots)
        bgL = cv2.medianBlur(np.clip(np.round(L), 0, 255).astype(np.uint8), ksz).astype(np.float32)
        dark = bgL - L
        lo = max(2.5, 0.35 * min_contrast)
        ok = region & ~prot
        # seeds must stand out from the skin's own grain (robust local noise level)
        hp = L - cv2.medianBlur(np.clip(np.round(L), 0, 255).astype(np.uint8), 5).astype(np.float32)
        noise = 1.4826 * cv2.medianBlur(np.clip(np.abs(hp) * 10, 0, 255).astype(np.uint8), 31).astype(np.float32) / 10
        seeds = (dark >= np.maximum(min_contrast, 4.0 * noise)) & ok
        low = (dark > lo) & ok
        H, W = region.shape
        # other seed pixels (neighbouring dots of a clump) do not count against a dot's isolation
        seeds_all = (dark >= np.maximum(min_contrast, 4.0 * noise) * 0.6) & ok
        # each dot is judged on its own seed blob (so the dots of a clump are handled one by one)
        sb = (dark >= 0.45 * np.maximum(min_contrast, 4.0 * noise) + 0.0) & ok & \
            cv2.dilate(seeds.astype(np.uint8), disk(1)).astype(bool)
        n, lab, st, _ = cv2.connectedComponentsWithStats(sb.astype(np.uint8), 8)
        dlin = edt(hard)                # ink lines; a soft shading stroke may carry freckles
        near_line = dlin <= 2.5
        ring_ok = ok & (dlin > 3.5)     # a line's anti-aliased edge does not count against isolation
        dotn = _dotness(L, seeds, length=15)    # isotropic darkness (a dot is dark along every direction)
        hole = np.zeros(region.shape, bool)
        cnt = 0
        for i in range(1, n):
            x0, y0, w, h, ar = st[i]
            if max(w, h) > 3 * max_d:
                continue
            sl = (slice(y0, y0 + h), slice(x0, x0 + w))
            m = lab[sl] == i
            dv = np.where(m, dark[sl], -1)
            pk = dv.max()
            if pk < min_contrast:
                continue
            core = dv >= 0.5 * pk
            cy, cx = np.nonzero(core)
            cw, ch = cx.max() - cx.min() + 1, cy.max() - cy.min() + 1
            if max(cw, ch) > max_d * 1.5 + 1 or core.sum() > (max_d * 1.2) ** 2:
                continue
            ncore = cv2.connectedComponents(core.astype(np.uint8), connectivity=8)[0] - 1
            if ncore == 1 and max(cw, ch) >= 6 and max(cw, ch) > 3.2 * max(1, min(cw, ch)):
                continue                  # one continuous stroke, not a dot (2+ cores = a clump)
            py, px = np.unravel_index(np.argmax(dv), dv.shape)
            if ncore == 1 and dotn[y0 + py, x0 + px] < 0.3 * pk:
                continue                  # the tip of a larger shape (tan-line corner, shadow wedge)
            if near_line[y0 + py, x0 + px] and dotn[y0 + py, x0 + px] < 0.5 * pk:
                continue                  # anti-aliased edge of a line, not a dot (a dot next to a
                #                           line is still dark along every direction)
            # isolation: a dot is darker than a ring around it on (nearly) all sides; a soft shading
            # stroke or band is not
            r = math.sqrt(core.sum() / math.pi)
            cxm, cym = x0 + cx.mean(), y0 + cy.mean()
            R1, R2 = r + 1.5, r + 3.5
            ya, yb = int(max(0, cym - R2 - 1)), int(min(H, cym + R2 + 2))
            xa, xb = int(max(0, cxm - R2 - 1)), int(min(W, cxm + R2 + 2))
            gy, gx = np.mgrid[ya:yb, xa:xb]
            rr = np.hypot(gx - cxm, gy - cym)
            ring = (rr >= R1) & (rr <= R2) & ring_ok[ya:yb, xa:xb] & ~seeds_all[ya:yb, xa:xb]
            if ring.sum() >= 6 and (dark[ya:yb, xa:xb][ring] > 0.35 * pk).mean() > 0.22:
                continue
            # a dot (or a clump of a few) is a closed island: the darker-than-half-peak area around it must
            # not run on past ~1.5 dot sizes (a tan-line corner, a shadow wedge or a band would)
            Rx = int(math.ceil(max_d * 1.5)) + 2
            pyg, pxg = y0 + py, x0 + px
            wa, wb = max(0, pyg - Rx), min(H, pyg + Rx + 1)
            va, vb = max(0, pxg - Rx), min(W, pxg + Rx + 1)
            isl = ((dark[wa:wb, va:vb] > 0.5 * pk) & region[wa:wb, va:vb]).astype(np.uint8)
            nl, ll = cv2.connectedComponents(isl, connectivity=8)
            lid = ll[pyg - wa, pxg - va]
            if lid > 0:
                comp = ll == lid
                if comp[0, :].any() or comp[-1, :].any() or comp[:, 0].any() or comp[:, -1].any():
                    continue
            ys2, xs2 = max(0, y0 - 3), max(0, x0 - 3)
            ye2, xe2 = min(H, y0 + h + 3), min(W, x0 + w + 3)
            mm = np.zeros((ye2 - ys2, xe2 - xs2), np.uint8)
            mm[y0 - ys2:y0 - ys2 + h, x0 - xs2:x0 - xs2 + w] = m
            mm = cv2.dilate(mm, disk(2)).astype(bool) & low[ys2:ye2, xs2:xe2]
            hole[ys2:ye2, xs2:xe2] |= mm
            cnt += 1
            found_all.append((x0 + px, y0 + py, float(pk)))
        if cnt == 0:
            break
        hole = cv2.dilate(hole.astype(np.uint8), disk(grow)).astype(bool) & region & ~prot
        ou = np.clip(np.round(out), 0, 255).astype(np.uint8)
        bgc = np.dstack([cv2.medianBlur(np.ascontiguousarray(ou[..., c]), ksz) for c in range(3)]).astype(np.float32)
        resid = out - bgc
        # residual outside holes (and outside lines) is the skin's own grain/bias; interpolate it in
        # line pixels next to a hole are treated as unknown (not as boundary values), so a line's
        # darkness never bleeds into the fill; only hole pixels are written back
        near = prot & cv2.dilate(hole.astype(np.uint8), disk(3)).astype(bool)
        resid_f = _harmonic_fill(np.where(near[..., None], 0, resid), hole | near)
        # restore the surrounding skin's fine grain at full strength, so the filled spot is not glassy:
        # white noise scaled to the high-pass level of untouched skin 4-10 px from the holes, per channel
        # (robust: median absolute deviation, so other dots and the dots' own soft edges just outside a
        # hole do not inflate it; v14a measured a 4 px ring with std and came out ~2x too strong)
        h8 = hole.astype(np.uint8)
        ring = (cv2.dilate(h8, disk(10)).astype(bool) & ~cv2.dilate(h8, disk(4)).astype(bool)
                & region & ~prot)
        hp = out - cv2.GaussianBlur(out, (0, 0), 1.2)
        def _mad(v):
            return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) > 8 else 0.0
        sd = np.array([_mad(hp[..., c][ring]) for c in range(3)], np.float32)
        sd = np.minimum(sd * CAL.get("erase_grain", 1.0), 3.0)
        grain = rng.standard_normal(region.shape).astype(np.float32)
        fill = bgc + resid_f + grain[..., None] * sd[None, None, :]
        out = np.where(hole[..., None], fill, out)
        removed |= hole
    clean = np.clip(np.round(out), 0, 255).astype(np.uint8)
    if return_dots:
        return clean, removed, found_all
    return clean, removed


# ----------------------------------------------------------------------------------------------
# density field
# ----------------------------------------------------------------------------------------------
def _blob_union(blobs, mx, my, jit, shape_p):
    """Soft union of rounded lobes, evaluated in warped coordinates (mx, my).
    Each blob: dict(c=[x, y], r=[rx, ry], a=angle_deg, w=weight 0..1, p=profile exponent (optional)).
    g = w * exp(-q**p) with q the elliptical radius (scaled by the smooth jitter field `jit`);
    the lobes combine as a soft maximum, min(1, (sum g**3)**(1/3)): a weak broad lobe does not pull the
    dense core of a strong one toward itself."""
    H, W = mx.shape
    acc = np.zeros((H, W), np.float32)
    for b in blobs:
        cx, cy = (float(v) for v in b["c"])
        rx, ry = (float(v) for v in b["r"])
        th = math.radians(float(b.get("a", 0.0)))
        w = float(b.get("w", 1.0))
        p = float(b.get("p", shape_p))
        c, s_ = math.cos(th), math.sin(th)
        # evaluate only where it matters (q < 4)
        R = 4.2 * max(rx, ry) + 40
        y0, y1 = max(0, int(cy - R)), min(H, int(cy + R) + 1)
        x0, x1 = max(0, int(cx - R)), min(W, int(cx + R) + 1)
        if y0 >= y1 or x0 >= x1:
            continue
        dx = mx[y0:y1, x0:x1] - cx
        dy = my[y0:y1, x0:x1] - cy
        u = (dx * c + dy * s_) / rx
        v = (-dx * s_ + dy * c) / ry
        q = np.sqrt(u * u + v * v) * jit[y0:y1, x0:x1]
        g = w * np.exp(-np.power(q, p))
        acc[y0:y1, x0:x1] += g ** 3
    return np.minimum(1.0, np.cbrt(acc)).astype(np.float32)


def density_field(shape, region, dense=None, blobs=None, kind="butt", seed=0, extent=None, fold=None,
                  cleft=None, **params):
    """Expected dots per 50x50 px at every pixel (float32).

    Defaults come from KIND_PARAMS[kind] (BUTT_PARAMS / SHOULDER_PARAMS, the calibrated values);
    any key passed in `params` overrides one of them.

    region   bool mask, hard support (the silhouette/cleft simply cut the field here)
    blobs    the dense zone as a few rounded, overlapping lobes (see _blob_union): density is
             floor + (peak - floor) * union(lobes). Rounded lobes have no edge that can run along a hem
             or a tan line. This is what the v14b maps use.
    dense    legacy: the dense zone as a polygon / polyline / bool mask; density falls off as
             exp(-(dist/falloff)**shape_p) with distance from it.
    falloff_jitter  the lobe radii (or the fall-off distance) vary by exp(+-jitter) with smooth noise
    warp_px, warp_scale, warp_px2, warp_scale2   two-scale noise warp of the coordinates, so iso-lines
             wiggle at two scales and never run parallel to a line
    floor    density everywhere in the support (light sprinkle)
    extent   optional bool mask: the field fades to 0 over `extent_fade` px (noise-modulated) outside it
    fold     optional polyline: no field within fold_gap px of it, fading in over fold_fade px
    cleft    optional polyline: density thins toward it to cleft_min x at the cleft over cleft_fade px
    noise_amp  multiplicative low-frequency patchiness (lognormal, +-)
    """
    P = dict(KIND_PARAMS.get(kind, BUTT_PARAMS))
    for k, v in params.items():
        if v is not None:
            P[k] = v
    H, W = shape[:2]
    peak, floor = float(P["peak"]), float(P["floor"])
    region = region.astype(bool)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ws = float(P["warp_scale"])
    n1 = value_noise((H, W), ws, seed + 11, octaves=2)
    n2 = value_noise((H, W), ws, seed + 12, octaves=2)
    n3 = value_noise((H, W), ws * 1.3, seed + 13, octaves=2)
    n4 = value_noise((H, W), float(P["noise_scale"]), seed + 14, octaves=3)
    n5 = value_noise((H, W), float(P["noise_scale"]) * 0.8, seed + 15, octaves=2)
    mx = xx + float(P["warp_px"]) * n1
    my = yy + float(P["warp_px"]) * n2
    if float(P.get("warp_px2", 0)) > 0:
        ws2 = float(P.get("warp_scale2", 24.0))
        mx += float(P["warp_px2"]) * value_noise((H, W), ws2, seed + 16, octaves=1)
        my += float(P["warp_px2"]) * value_noise((H, W), ws2, seed + 17, octaves=1)
    jit = np.exp(float(P["falloff_jitter"]) * n3).astype(np.float32)
    if blobs:
        g = _blob_union(blobs, mx.astype(np.float32), my.astype(np.float32), jit, float(P["shape_p"]))
    elif dense is not None:
        if isinstance(dense, np.ndarray) and dense.dtype == bool:
            dm = dense
        else:
            shapes = dense if (len(dense) and isinstance(dense[0][0], (list, tuple))) else [dense]
            dm = np.zeros((H, W), bool)
            for pl in shapes:
                if len(pl) >= 3 and all(len(q) == 2 for q in pl):
                    dm |= poly_mask((H, W), pl)          # polygon of (x, y)
                else:
                    dm |= polyline_mask((H, W), pl)      # polyline of (x, y[, halfwidth])
        D0 = edt(dm)
        D = cv2.remap(D0, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_REPLICATE)
        lam = float(P["falloff"]) / jit
        g = np.exp(-np.power(np.maximum(D, 0) / lam, float(P["shape_p"])))
    else:
        g = np.zeros((H, W), np.float32)
    dens = floor + (peak - floor) * g
    dens = dens * np.exp(float(P["noise_amp"]) * n4)

    if cleft is not None:
        dc = dist_to_polyline((H, W), cleft)
        dc = dc * np.exp(0.25 * n5)
        dens *= P["cleft_min"] + (1 - P["cleft_min"]) * smoothstep(0, P["cleft_fade"], dc)
    if extent is not None:
        dout = edt(extent.astype(bool))           # distance outside the extent
        fw = float(P["extent_fade"]) * np.exp(0.45 * n5)
        dens *= np.where(extent, 1.0, np.exp(-(dout / np.maximum(fw, 3)) ** 2 * 2.2))
    if fold is not None:
        df = dist_to_polyline((H, W), fold)
        dens *= smoothstep(P["fold_gap"], P["fold_gap"] + P["fold_fade"] * np.exp(0.3 * n2), df)
    dens = np.where(region, dens, 0).astype(np.float32)
    return dens


def save_density(dens, path_png, scale=100.0):
    """16-bit PNG (value = dots per 50x50 * `scale`) plus .npy (float32)."""
    v = np.clip(np.round(dens * scale), 0, 65535).astype(np.uint16)
    cv2.imwrite(path_png, v)
    np.save(os.path.splitext(path_png)[0] + ".npy", dens.astype(np.float32))


def load_density(path):
    if path.endswith(".npy"):
        return np.load(path)
    v = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32)
    return v / 100.0


# ----------------------------------------------------------------------------------------------
# point process
# ----------------------------------------------------------------------------------------------
DOT_FIELDS = ["x", "y", "d", "aspect", "angle", "tone", "hue", "lobes", "lobe_seed"]


def _sample_positions(lam, n, rng):
    """n positions distributed by the intensity map lam (pixel choice + uniform jitter)."""
    flat = lam.ravel().astype(np.float64)
    nz = np.flatnonzero(flat > 0)
    w = flat[nz]
    s = w.sum()
    if n <= 0 or s <= 0:
        return np.zeros((0, 2))
    idx = nz[rng.choice(len(nz), size=n, p=w / s)]
    ys, xs = np.divmod(idx, lam.shape[1])
    return np.stack([xs + rng.random(n), ys + rng.random(n)], 1)


def sample_dots(density, seed, loose_frac=None, loose_frac_dense=None, cluster_mean=None, cluster_sigma=None,
                size_median=None, size_sigma_log=None, size_min=None, size_max=None,
                size_density_gain=None, tone_mix=None, min_sep_factor=None, oversample=1.10,
                size_scale=1.0, kind=None, max_cluster=None, avoid=None, faint_size_factor=None):
    """Clumped inhomogeneous point process following `density` (expected dots per 50x50 px).

    A share `loose_frac` of the dots is placed independently; the rest come in clusters (Thomas
    process: a parent drawn from the density, 1 + Poisson(cluster_mean-1) children, Gaussian spread
    of cluster_sigma px). Centres closer than min_sep_factor*(r1+r2) are rejected, so dots may touch
    or overlap a little but never stack into a blob. Returns an (N, 9) float array with columns
    DOT_FIELDS: x, y, d (visible diameter px), aspect, angle, tone (0..1 strength class mix),
    hue (-1..1 grey-brown..reddish), lobes (0-2 irregular side lobes), lobe_seed.
    """
    rng = np.random.default_rng(seed)
    kd = KIND_SAMPLE.get(kind, {}) if kind else {}
    p = lambda v, k: (kd[k] if k in kd else CAL[k]) if v is None else v
    loose_frac = p(loose_frac, "loose_frac")
    if max_cluster is None:
        max_cluster = kd.get("max_cluster", 99)
    faint_size_factor = p(faint_size_factor, "faint_size_factor")
    cluster_mean = p(cluster_mean, "cluster_mean")
    cs0, cs1 = p(cluster_sigma, "cluster_sigma")
    size_median = p(size_median, "size_median") * size_scale
    size_sigma_log = p(size_sigma_log, "size_sigma_log")
    size_min = p(size_min, "size_min")
    size_max = p(size_max, "size_max") * size_scale
    size_density_gain = p(size_density_gain, "size_density_gain")
    tone_mix = p(tone_mix, "tone_mix")
    min_sep_factor = p(min_sep_factor, "min_sep_factor")

    dens = np.maximum(density.astype(np.float64), 0)
    lam = dens / WIN_AREA
    # loose share rises with density: clumps and gaps where the field is sparse, a near-random
    # stipple where it is dense (as in the comic crescent)
    lf_dense = p(loose_frac_dense, "loose_frac_dense")
    pk = max(float(dens.max()), 1e-6)
    lf = loose_frac + (lf_dense - loose_frac) * np.clip(dens / pk, 0, 1) ** 1.5
    lam_l = lam * lf * oversample
    lam_c = lam * (1 - lf) * oversample
    n_loose = rng.poisson(lam_l.sum())
    n_par = rng.poisson(lam_c.sum() / cluster_mean)
    pts = [_sample_positions(lam_l, n_loose, rng)]
    # cluster parents never sit on a tan step or garment edge (`avoid`): a clump there reads as a row
    # or a smudge along the line
    lam_p = lam_c if avoid is None else np.where(avoid, 0, lam_c)
    par = _sample_positions(lam_p, n_par, rng)
    kids = []
    for (px, py) in par:
        k = min(1 + rng.poisson(max(cluster_mean - 1, 0)), int(max_cluster))
        sg = rng.uniform(cs0, cs1)
        off = rng.normal(0, sg, (k, 2))
        kids.append(np.array([[px, py]]) + off)
    if kids:
        pts.append(np.concatenate(kids, 0))
    P = np.concatenate(pts, 0) if pts else np.zeros((0, 2))
    H, W = dens.shape
    ok = (P[:, 0] >= 0) & (P[:, 0] < W) & (P[:, 1] >= 0) & (P[:, 1] < H)
    P = P[ok]
    if len(P) == 0:
        return np.zeros((0, len(DOT_FIELDS)), np.float32)
    dv = dens[P[:, 1].astype(int), P[:, 0].astype(int)]
    P = P[dv > 0.05]
    dv = dv[dv > 0.05]
    rng.shuffle(order := np.arange(len(P)))
    P, dv = P[order], dv[order]
    n = len(P)
    # sizes: lognormal, slightly larger where dense
    dn = np.clip(dv / max(CAL["butt_peak"], 1e-6), 0, 1.2)
    d = np.exp(rng.normal(np.log(size_median), size_sigma_log, n)) * (1 + size_density_gain * (dn - 0.5))
    d = np.clip(d, size_min, size_max)
    # tone class: dark / typical / faint, correlated with size (big dots tend to be darker)
    u = rng.random(n)
    zs = (np.log(d) - np.log(size_median)) / max(size_sigma_log, 1e-3)
    u = np.clip(u + 0.12 * zs, 0, 0.9999)
    c0, c1 = tone_mix[0], tone_mix[0] + tone_mix[1]
    tone = np.where(u > 1 - c0, 1.0 + 0.0 * u, np.where(u > 1 - c1, 0.5, 0.0))
    tone = np.clip(tone + rng.normal(0, 0.12, n), 0, 1)
    d = np.clip(np.where(tone < 0.25, d * faint_size_factor, d), size_min, size_max)   # faint specks are smaller
    aspect = 1.0 + np.abs(rng.normal(0, 0.22, n))
    angle = rng.uniform(0, np.pi, n)
    hue = np.clip(rng.normal(0, 0.45, n), -1, 1)
    lobes = np.where(d > 1.7, rng.choice([0, 1, 1, 2], n), np.where(rng.random(n) < 0.25, 1, 0))
    lseed = rng.integers(0, 2 ** 31 - 1, n)
    D = np.stack([P[:, 0], P[:, 1], d, aspect, angle, tone, hue, lobes, lseed.astype(np.float64)], 1)
    # rejection of stacked centres (grid hash), in order of decreasing size so big dots survive
    D = D[np.argsort(-D[:, 2], kind="stable")]
    cell = 6.0
    grid = {}
    keep = []
    for i, row in enumerate(D):
        x, y, r = row[0], row[1], row[2] / 2
        gx, gy = int(x // cell), int(y // cell)
        bad = False
        for ix in (gx - 1, gx, gx + 1):
            for iy in (gy - 1, gy, gy + 1):
                for j in grid.get((ix, iy), ()):
                    q = D[j]
                    if (q[0] - x) ** 2 + (q[1] - y) ** 2 < (min_sep_factor * (r + q[2] / 2)) ** 2:
                        bad = True
                        break
                if bad:
                    break
            if bad:
                break
        if not bad:
            grid.setdefault((gx, gy), []).append(i)
            keep.append(i)
    D = D[sorted(keep)]
    return D.astype(np.float32)


def dots_to_json(dots):
    """Exact: float32 values are written with repr (round-trips bit for bit), lobe seeds as ints."""
    out = []
    for row in np.asarray(dots, np.float32):
        d = {k: float(v) for k, v in zip(DOT_FIELDS, row)}
        d["lobes"], d["lobe_seed"] = int(row[7]), int(row[8])
        out.append(d)
    return out


def dots_from_json(lst):
    return np.array([[d[k] for k in DOT_FIELDS] for d in lst], np.float32).reshape(-1, len(DOT_FIELDS))


# ----------------------------------------------------------------------------------------------
# render
# ----------------------------------------------------------------------------------------------
def _dot_stamp(row, ss=8):
    """Coverage stamp of one dot (float32 HxW at 1x) and its top-left integer offset."""
    x, y, d, asp, ang, tone, hue, lobes, lseed = [float(v) for v in row]
    rng = np.random.default_rng(int(lseed))
    # a half-max diameter d after a 0.35 px soft edge: core radius a bit smaller
    r = max(0.35, d / 2.0 - 0.08)
    R = int(math.ceil(r * asp + r + 2.5))
    x0, y0 = int(math.floor(x)) - R, int(math.floor(y)) - R
    n = 2 * R + 1
    S = n * ss
    canvas = np.zeros((S, S), np.uint8)

    def ell(cx, cy, rx, ry, th):
        cxs, cys = (cx - x0) * ss, (cy - y0) * ss
        cv2.ellipse(canvas, (int(round(cxs * 16)), int(round(cys * 16))),
                    (max(1, int(round(rx * ss * 16))), max(1, int(round(ry * ss * 16)))),
                    math.degrees(th), 0, 360, 255, -1, cv2.LINE_AA, 4)

    # area-preserving ellipse: rx*ry = r*r
    rx, ry = r * math.sqrt(asp), r / math.sqrt(asp)
    ell(x, y, rx, ry, ang)
    for _ in range(int(lobes)):
        a2 = rng.uniform(0, 2 * math.pi)
        f = rng.uniform(0.45, 0.7)
        off = r * rng.uniform(0.45, 0.8)
        ell(x + off * math.cos(a2), y + off * math.sin(a2), r * f, r * f * rng.uniform(0.7, 1.0), rng.uniform(0, math.pi))
    m = cv2.resize(canvas.astype(np.float32) / 255.0, (n, n), interpolation=cv2.INTER_AREA)
    sig = CAL["stamp_blur_small"] if d < CAL["stamp_small_d"] else CAL["stamp_blur"]
    m = cv2.GaussianBlur(m, (0, 0), sig)
    return m, x0, y0


def dot_colour_mult(tone, hue):
    """Per-dot multiplier (RGB, at full strength on pale skin) from the tone (0 faint .. 1 dark)
    and hue jitter (-1 greyer .. +1 redder). All warm grey-brown / reddish-brown, never orange or grey."""
    dk, ty, fa = (np.array(CAL[k], np.float32) for k in ("mult_dark", "mult_typ", "mult_faint"))
    t = float(tone)
    m = fa + (ty - fa) * min(t / 0.5, 1.0) if t <= 0.5 else ty + (dk - ty) * ((t - 0.5) / 0.5)
    h = float(hue)
    m = m * np.array([1 + 0.035 * h, 1 - 0.01 * h, 1 - 0.03 * h], np.float32)
    return np.clip(m, 0.2, 0.95)


def keepout_mask(visible, clear_px=None, extra_lines=None):
    """Pixels where no dot may touch: everything within clear_px of non-visible pixels or lines."""
    if clear_px is None:
        clear_px = CAL["clear_px"]
    bad = ~visible.astype(bool)
    if extra_lines is not None:
        bad |= extra_lines.astype(bool)
    return edt(bad) < clear_px + 0.5


def dot_footprint(row, ss=8):
    """(stamp, x0, y0, foot) of one dot; foot = stamp > 0.08 (the part that counts for keep-out)."""
    m, x0, y0 = _dot_stamp(row, ss)
    return m, x0, y0, m > 0.08


def _footprint_hits(foot, x0, y0, mask):
    """(pixels of the footprint inside the image, of those how many are True in `mask`)."""
    H, W = mask.shape
    h, w = foot.shape
    ya, yb, xa, xb = max(y0, 0), min(y0 + h, H), max(x0, 0), min(x0 + w, W)
    if ya >= yb or xa >= xb:
        return 0, 0
    f = foot[ya - y0:yb - y0, xa - x0:xb - x0]
    return int(f.sum()), int((mask[ya:yb, xa:xb] & f).sum())


def render_layer(shape, dots, visible_mask, tan, clear_px=None, tan_strength=None, extra_lines=None, ss=8,
                 opacity=1.0):
    """The freckle layer of a dot field: per-pixel log multiplier (H, W, 3), coverage alpha and the
    indices of the dots drawn. A dot whose footprint comes within clear_px of a non-visible pixel or a
    line is dropped whole (never clipped)."""
    if tan_strength is None:
        tan_strength = CAL["tan_strength"]
    H, W = shape[:2]
    ko = keepout_mask(visible_mask, clear_px, extra_lines)
    tanf = tan.astype(np.float32)
    logm = np.zeros((H, W, 3), np.float32)
    alpha = np.zeros((H, W), np.float32)
    kept = []
    for i, row in enumerate(dots):
        m, x0, y0 = _dot_stamp(row, ss)
        h, w = m.shape
        ya, yb, xa, xb = max(y0, 0), min(y0 + h, H), max(x0, 0), min(x0 + w, W)
        if ya >= yb or xa >= xb:
            continue
        sub = m[ya - y0:yb - y0, xa - x0:xb - x0]
        foot = sub > 0.08
        if (ko[ya:yb, xa:xb] & foot).any() or foot.sum() != (m > 0.08).sum():
            continue
        st = 1.0 - (1.0 - tan_strength) * tanf[ya:yb, xa:xb]
        mult = dot_colour_mult(row[5], row[6])
        a = sub * st * opacity
        # combine overlapping dots multiplicatively (like ink layers)
        logm[ya:yb, xa:xb] += np.log(1 - a[..., None] * (1 - mult[None, None, :]))
        alpha[ya:yb, xa:xb] = 1 - (1 - alpha[ya:yb, xa:xb]) * (1 - a)
        kept.append(i)
    return logm, alpha, np.array(kept, int)


def apply_layer(img, logm, mask=None):
    """Multiply a freckle layer into an image, only where `mask` is True."""
    lm = logm if mask is None else logm * mask[..., None].astype(np.float32)
    out = img[..., :3].astype(np.float32) * np.exp(lm)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def unrender(img, logm, mask=None):
    """Remove a freckle layer that apply_layer() put in (exact up to rounding: +-1 level)."""
    lm = logm if mask is None else logm * mask[..., None].astype(np.float32)
    out = img[..., :3].astype(np.float32) * np.exp(-lm)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def render(img, dots, visible_mask, tan, clear_px=None, tan_strength=None, extra_lines=None, ss=8,
           return_layers=False, opacity=1.0):
    """Multiply the dots onto `img` (one image; apply_pair() does a clothed + bare pair).

    visible_mask  bool, skin where dots may show (not clothing, ink, rim band, hair, background)
    tan           float tan-ness map in [0,1] (1 = tan) or bool; dots show at tan_strength on tan
    clear_px      dots whose footprint comes within clear_px of a non-visible pixel / line are dropped
                  whole (never clipped against a hem or outline)
    Returns (out uint8, alpha float32 [, kept indices]).
    """
    logm, alpha, kept = render_layer(img.shape, dots, visible_mask, tan, clear_px, tan_strength, extra_lines,
                                     ss, opacity)
    out = apply_layer(img, logm, visible_mask)
    if return_layers:
        return out, alpha, kept
    return out, alpha


# ----------------------------------------------------------------------------------------------
# stats
# ----------------------------------------------------------------------------------------------
def _nn(xy):
    if len(xy) < 2:
        return np.full(len(xy), np.nan), np.full(len(xy), -1)
    d2 = ((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)
    np.fill_diagonal(d2, np.inf)
    j = d2.argmin(1)
    return np.sqrt(d2[np.arange(len(xy)), j]), j


def clark_evans(xy, area, perimeter=None):
    """Clark-Evans R (1 = random, <1 clumped, >1 even) with the Donnelly edge correction."""
    n = len(xy)
    if n < 3 or area <= 0:
        return float("nan")
    nn, _ = _nn(xy)
    exp = 0.5 * math.sqrt(area / n)
    if perimeter:
        exp += (0.0514 + 0.041 / math.sqrt(n)) * perimeter / n
    return float(nn.mean() / exp)


def window_density(xy, mask, win=50, step=5, min_cover=0.6):
    """Per-window counts (normalised to a full 50x50) over windows mostly inside `mask`.
    Returns (max, p90, median, best window (x,y))."""
    H, W = mask.shape
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return dict(max=0.0, p90=0.0, median=0.0, at=None, n_windows=0)
    ii = cv2.integral(mask.astype(np.uint8))
    cnt = np.zeros((H, W), np.float32)
    if len(xy):
        xi = np.clip(xy[:, 0].astype(int), 0, W - 1)
        yi = np.clip(xy[:, 1].astype(int), 0, H - 1)
        np.add.at(cnt, (yi, xi), 1)
    ic = cv2.integral(cnt.astype(np.float64))
    vals = []
    for y in range(max(0, ys.min() - win // 2), min(H - win, ys.max()), step):
        for x in range(max(0, xs.min() - win // 2), min(W - win, xs.max()), step):
            cov = (ii[y + win, x + win] - ii[y, x + win] - ii[y + win, x] + ii[y, x]) / float(win * win)
            if cov < min_cover:
                continue
            c = ic[y + win, x + win] - ic[y, x + win] - ic[y + win, x] + ic[y, x]
            # count only dots inside the mask
            vals.append((c / cov, x, y))
    if not vals:
        return dict(max=0.0, p90=0.0, median=0.0, at=None, n_windows=0)
    v = np.array([t[0] for t in vals])
    b = vals[int(v.argmax())]
    return dict(max=float(v.max()), p90=float(np.percentile(v, 90)), median=float(np.median(v)),
                at=[int(b[1]), int(b[2])], n_windows=len(vals))


def line_profile(xy, line_pts_or_mask, region, side_mask=None, bins=(-40, -24, -12, -4, 0, 4, 12, 24, 40)):
    """Dot density (per 50x50) in distance bands from a line (signed if side_mask is given:
    negative = inside side_mask). Used for the stencil check."""
    H, W = region.shape
    if isinstance(line_pts_or_mask, np.ndarray) and line_pts_or_mask.dtype == bool:
        lm = line_pts_or_mask
    else:
        lm = polyline_mask((H, W), line_pts_or_mask, 1.0)
    d = edt(lm)
    if side_mask is not None:
        d = np.where(side_mask, -d, d)
    out = []
    xi = np.clip(xy[:, 0].astype(int), 0, W - 1) if len(xy) else np.zeros(0, int)
    yi = np.clip(xy[:, 1].astype(int), 0, H - 1) if len(xy) else np.zeros(0, int)
    for a, b in zip(bins[:-1], bins[1:]):
        band = region & (d >= a) & (d < b)
        area = band.sum()
        n = int(band[yi, xi].sum()) if len(xy) else 0
        out.append(dict(band=[a, b], area=int(area), dots=n,
                        per50=(n / area * WIN_AREA) if area > 50 else None))
    return out


def stencil_field(density, line_pts_or_mask, region, within=30):
    """How strongly the density field's iso-lines follow a line: weighted mean |cos| between the
    density gradient and the line's distance gradient within `within` px of the line.
    ~0.64 = unrelated (random orientation), 1.0 = iso-lines exactly parallel to the line."""
    H, W = density.shape
    if isinstance(line_pts_or_mask, np.ndarray) and line_pts_or_mask.dtype == bool:
        lm = line_pts_or_mask
    else:
        lm = polyline_mask((H, W), line_pts_or_mask, 1.0)
    d = edt(lm)
    ds = cv2.GaussianBlur(density.astype(np.float32), (0, 0), 3)
    gx, gy = cv2.Sobel(ds, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(ds, cv2.CV_32F, 0, 1, ksize=5)
    hx, hy = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=5)
    sel = region & (d < within) & (d > 2) & (cv2.erode(region.astype(np.uint8), disk(3)).astype(bool))
    gm = np.sqrt(gx ** 2 + gy ** 2)
    hm = np.sqrt(hx ** 2 + hy ** 2)
    ok = sel & (gm > 1e-4) & (hm > 1e-4)
    if ok.sum() < 20:
        return float("nan")
    cos = np.abs(gx * hx + gy * hy)[ok] / (gm[ok] * hm[ok])
    return float((cos * gm[ok]).sum() / gm[ok].sum())


def stats(dots, regions=None, lines=None, density=None, side_masks=None, visible=None, kept=None):
    """Summary numbers for a dot set.

    regions  dict name -> bool mask: count, per-50x50 window density (max/p90/median), area density
    lines    dict name -> polyline or bool mask: share of dots within 3 px / 6 px, line profile,
             and the 'hugging ratio' (density within 6 px of the line / density 6-24 px away; ~1 is
             natural, >1.6 means a row of dots along the line)
    density  optional density map: adds the stencil_field score per line (iso-line alignment)
    """
    D = np.asarray(dots, np.float32).reshape(-1, len(DOT_FIELDS))
    if kept is not None:
        D = D[kept]
    xy = D[:, :2].astype(np.float64)
    res = dict(count=int(len(D)))
    if len(D):
        dd = D[:, 2]
        res["size"] = dict(median=float(np.median(dd)), p10=float(np.percentile(dd, 10)),
                           p90=float(np.percentile(dd, 90)), max=float(dd.max()))
        tones = D[:, 5]
        res["tone"] = dict(dark=float((tones > 0.75).mean()), typical=float(((tones > 0.25) & (tones <= 0.75)).mean()),
                           faint=float((tones <= 0.25).mean()))
        nn, j = _nn(xy)
        if len(D) > 1:
            touch = nn <= (D[:, 2] / 2 + D[j, 2] / 2 + 0.6)
            res["nn"] = dict(median=float(np.nanmedian(nn)), p10=float(np.nanpercentile(nn, 10)),
                             p90=float(np.nanpercentile(nn, 90)), cv=float(np.nanstd(nn) / np.nanmean(nn)))
            res["touching_share"] = float(touch.mean())
    regions = regions or {}
    res["regions"] = {}
    for name, m in regions.items():
        m = m.astype(bool)
        H, W = m.shape
        inside = m[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)] if len(xy) else np.zeros(0, bool)
        sub = xy[inside]
        area = float(m.sum())
        cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        per = float(sum(cv2.arcLength(c, True) for c in cnts))
        r = dict(count=int(inside.sum()), area_px=int(area),
                 mean_per50=float(inside.sum() / max(area, 1) * WIN_AREA),
                 clark_evans=clark_evans(sub, area, per) if len(sub) >= 3 else None)
        r["window"] = window_density(sub, m)
        if len(sub) >= 2:
            nn2, j2 = _nn(sub)
            ds = D[inside, 2]
            r["touching_share"] = float((nn2 <= ds / 2 + ds[j2] / 2 + 0.6).mean())
        res["regions"][name] = r
    res["lines"] = {}
    for name, ln in (lines or {}).items():
        if isinstance(ln, np.ndarray) and ln.dtype == bool:
            lm = ln
        else:
            ref = next(iter(regions.values())) if regions else None
            shape = ref.shape if ref is not None else (int(xy[:, 1].max()) + 50, int(xy[:, 0].max()) + 50)
            lm = polyline_mask(shape, ln, 1.0)
        d = edt(lm)
        H, W = d.shape
        dv = d[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)] if len(xy) else np.zeros(0)
        # area-normalised hugging ratio
        reg = None
        for m in regions.values():
            reg = m.astype(bool) if reg is None else (reg | m.astype(bool))
        if reg is None:
            reg = np.ones(d.shape, bool)
        a_near = float((reg & (d < 6)).sum())
        a_mid = float((reg & (d >= 6) & (d < 24)).sum())
        n_near = float((dv < 6).sum())
        n_mid = float(((dv >= 6) & (dv < 24)).sum())
        hug = (n_near / a_near) / (n_mid / a_mid) if (a_near > 0 and a_mid > 0 and n_mid > 0) else None
        r = dict(within3=int((dv < 3).sum()), within6=int((dv < 6).sum()), hugging_ratio=hug,
                 n_mid=int(n_mid), a_near=a_near, a_mid=a_mid)
        if density is not None:
            r["stencil_field"] = stencil_field(density, lm, reg)
        sm = side_masks.get(name) if side_masks else None
        r["profile"] = line_profile(xy, lm, reg, sm)
        res["lines"][name] = r
    return res


def measure_render(before, after, mask, min_contrast=8.0):
    """Detect the visible dots that a render added (detector on `after`, inside mask)."""
    return detect_dots(after, mask, min_contrast=min_contrast, max_d=6.0)


# ----------------------------------------------------------------------------------------------
# views: JSON area definitions -> masks, density maps, dots
# ----------------------------------------------------------------------------------------------
def area_masks(area, shape, bare_img=None):
    """Masks for one area definition (see maps/<view>.json)."""
    H, W = shape[:2]
    support = poly_mask((H, W), area["support"])
    for ex in area.get("exclude", []):
        support &= ~poly_mask((H, W), ex)
    extent = poly_mask((H, W), area["extent"]) if area.get("extent") else None
    return support, extent


def area_density(area, shape, bare_img=None):
    """The area's density map. An area with `mirror_map` (the other profile's area definition) uses that
    area's map flipped left-right (x -> W - 1 - x), clipped to its own support: the two profiles of a
    turnaround are mirror images, so their fields match, while the dots still use the area's own seed."""
    if area.get("mirror_map"):
        src = area["mirror_map"]
        d = area_density(src, shape, None if bare_img is None else bare_img[:, ::-1])[:, ::-1]
        support, _ = area_masks(area, shape, bare_img)
        return np.ascontiguousarray(np.where(support, d, 0.0)).astype(np.float32)
    support, extent = area_masks(area, shape, bare_img)
    p = dict(area.get("params", {}))
    return density_field(shape, support, dense=area.get("dense"), blobs=area.get("blobs"), extent=extent,
                         fold=area.get("fold"), cleft=area.get("cleft"), seed=int(area["seed"]),
                         kind=area.get("kind", "butt"), **p)


def area_hash(area, shape):
    """Fingerprint of everything a density map depends on (area definition, image shape, kind
    defaults, tool version). Saved next to each map; a map whose fingerprint differs is rebuilt."""
    import hashlib
    kind = area.get("kind", "butt")
    blob = json.dumps(dict(area={k: area[k] for k in sorted(area) if k not in ("note",)}, shape=list(shape[:2]),
                           kind_params=KIND_PARAMS.get(kind), version=TOOL_VERSION), sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()[:16]


def load_area_map(maps_dir, view, name, shape):
    """The saved density map of one area if it exists AND matches the current area definition and
    shape (fingerprint); otherwise None (the caller rebuilds it)."""
    if not maps_dir:
        return None
    base = os.path.join(maps_dir, f"{view['name']}_{name}")
    if not (os.path.exists(base + ".npy") and os.path.exists(base + ".hash")):
        return None
    with open(base + ".hash") as f:
        if f.read().strip() != area_hash(view["areas"][name], shape):
            print(f"freckles14: {base}.npy is stale (area definition or shape changed); rebuilding it",
                  file=sys.stderr)
            return None
    d = np.load(base + ".npy")
    if d.shape != tuple(shape[:2]):
        return None
    return d


def load_view(path_or_name):
    p = path_or_name
    if not os.path.exists(p):
        p = os.path.join(HERE, "maps", path_or_name + ".json")
    with open(p) as f:
        return json.load(f)


def view_masks(clothed, bare, view=None, exclude_polys=None):
    """Masks shared by the whole pipeline, all derived from the images:

    vis_bare, vis_clothed  skin where a dot may show (no ink, rim band, hair, clothing). Pixels that are
                           identical in both images get the same value in both, so the one freckle
                           layer gives identical pixels there.
    tan                    soft tan-ness of the bare image (1 = tan)
    occ_clothed            skin of the bare image that the clothed image hides (garments, garment ink)
    hem                    skin-side edge of every garment in the clothed image (1.5 px wide)
    tan_step               the tan lines (pale/tan boundary) of the bare image, inside the skin
    ink                    ink lines of the bare image (outline, cleft, fold, creases)
    lines_bare, lines_clothed, same
    """
    H, W = bare.shape[:2]
    skin_b = skin_mask(bare)
    skin_c = skin_mask(clothed)
    tan = tan_map(bare, skin_b)
    lines_b = line_mask(bare)
    lines_c = line_mask(clothed) | lines_b
    hair_b = hair_mask(bare, 1)
    vis_b = skin_b & ~lines_b & ~hair_b
    vis_c = skin_c & ~lines_c & skin_b & ~hair_mask(clothed, 1)
    for ex in (exclude_polys or []):
        pm = poly_mask((H, W), ex)
        vis_b &= ~pm
        vis_c &= ~pm
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    vis_c = np.where(same, vis_b, vis_c & vis_b)
    occ = vis_b & ~vis_c
    occ = cv2.morphologyEx(occ.astype(np.uint8), cv2.MORPH_OPEN, disk(1)).astype(bool) | (occ & ~same)
    hem = vis_c & (edt(occ) <= 1.5)
    traw = tan_map(bare, None) > 0.5
    interior = cv2.erode((fill_small_holes(skin_b, 60, bare) & ~hair_b).astype(np.uint8), disk(3)).astype(bool)
    step = (traw ^ cv2.erode(traw.astype(np.uint8), disk(1)).astype(bool)) & interior
    n, lab, st, _ = cv2.connectedComponentsWithStats(step.astype(np.uint8), 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, 4] >= 20
    step = keep[lab]
    return dict(vis_bare=vis_b, vis_clothed=vis_c, tan=tan, lines_bare=lines_b, lines_clothed=lines_c,
                occ_clothed=occ, hem=hem, tan_step=step, ink=lines_b, same=same)


# ----------------------------------------------------------------------------------------------
# fitting a dot field to the images (applies to BOTH images, so they keep sharing one field)
# ----------------------------------------------------------------------------------------------
def fit_to_clothing(dots, masks, sliver=None, max_shift=4.0):
    """Garments occlude the field the way they do in the comic: a dot at a hem is simply cut by it
    (tucked under the cuff). Only a dot of which just a sliver (< `sliver` of its footprint) would
    show is moved (in the field, so in both images) until it is fully under the garment: a lone
    sliver stuck to a hem line reads as a speck on the line. Returns (dots, n_moved, n_dropped)."""
    if sliver is None:
        sliver = CAL["clothing_sliver_frac"]
    occ = masks["occ_clothed"]
    if not occ.any() or len(dots) == 0:
        return dots, 0, 0
    d_out = edt(occ)
    d_in = edt(~occ)
    sdist = (d_out - d_in).astype(np.float32)
    sm = cv2.GaussianBlur(sdist, (0, 0), 1.5)
    gy, gx = np.gradient(sm)
    H, W = occ.shape
    D = np.array(dots, np.float32, copy=True)
    keep = np.ones(len(D), bool)
    moved = 0
    for i in range(len(D)):
        x, y = float(D[i, 0]), float(D[i, 1])
        xi, yi = min(max(int(x), 0), W - 1), min(max(int(y), 0), H - 1)
        if abs(sdist[yi, xi]) > 6:
            continue
        m, x0, y0, foot = dot_footprint(D[i])
        n, no = _footprint_hits(foot, x0, y0, occ)
        if n == 0 or no == 0 or no == n or (n - no) >= sliver * n:
            continue                          # fully visible, fully hidden, or a real cut dot
        g = np.array([gx[yi, xi], gy[yi, xi]], np.float64)
        g = g / (np.linalg.norm(g) + 1e-9)
        ok = False
        for step in np.arange(0.5, max_shift + 0.01, 0.5):
            row = D[i].copy()
            row[0], row[1] = x - step * g[0], y - step * g[1]
            m, x0, y0, foot = dot_footprint(row)
            n, no = _footprint_hits(foot, x0, y0, occ)
            if no == n:
                D[i] = row
                moved += 1
                ok = True
                break
        if not ok:
            keep[i] = False
    return D[keep], moved, int((~keep).sum())


def _drawn_mask_idx(D, ko):
    """Indices of dots whose footprint is clear of the keep-out mask (= drawn by render_layer)."""
    out = []
    for i, row in enumerate(D):
        m, x0, y0, foot = dot_footprint(row)
        n, hit = _footprint_hits(foot, x0, y0, ko)
        if n == int(foot.sum()) and n > 0 and hit == 0:
            out.append(i)
    return np.array(out, int)


def _clusters(xy, link=6.0):
    """Single-linkage groups of points closer than `link` px. Returns a list of index arrays."""
    n = len(xy)
    if n == 0:
        return []
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    d2 = ((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)
    ii, jj = np.nonzero(np.triu(d2 < link * link, 1))
    for a, b in zip(ii, jj):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    groups = {}
    for a in range(n):
        groups.setdefault(find(a), []).append(a)
    return [np.array(g, int) for g in groups.values()]


def find_line_clusters(xy, line_dist, link=6.0, min_size=3, near=12.0):
    """Clumps (>= min_size dots chained within `link` px) whose centroid is within `near` px of a
    tan step or garment edge."""
    H, W = line_dist.shape
    bad = []
    for g in _clusters(xy, link):
        if len(g) < min_size:
            continue
        c = xy[g].mean(0)
        if line_dist[min(max(int(c[1]), 0), H - 1), min(max(int(c[0]), 0), W - 1)] < near:
            bad.append(g)
    return bad


def find_rows(xy, line_mask_, within=50.0, band=4.0, span=50.0, min_n=5, max_angle=20.0):
    """Rows of dots parallel to a line: >= min_n dots within +-band px of a straight line through a
    dot, running parallel (within max_angle deg) to the nearest tan step / garment edge, spread over
    at most `span` px, all within `within` px of that line. Returns a list of index arrays."""
    if len(xy) < min_n or not line_mask_.any():
        return []
    H, W = line_mask_.shape
    dl = edt(line_mask_)
    sm = cv2.GaussianBlur(dl.astype(np.float32), (0, 0), 3.0)
    gy, gx = np.gradient(sm)
    xi = np.clip(xy[:, 0].astype(int), 0, W - 1)
    yi = np.clip(xy[:, 1].astype(int), 0, H - 1)
    near = dl[yi, xi] < within
    nv = np.stack([gx[yi, xi], gy[yi, xi]], 1)
    nv = nv / (np.linalg.norm(nv, axis=1, keepdims=True) + 1e-9)
    rows = []
    cosmax = math.cos(math.radians(max_angle))
    for i in np.nonzero(near)[0]:
        t = np.array([-nv[i, 1], nv[i, 0]])
        d = xy - xy[i]
        along = d @ t
        perp = d @ nv[i]
        sel = near & (np.abs(perp) <= band) & (np.abs(along) <= span / 2)
        sel &= np.abs(nv @ nv[i]) >= cosmax
        if sel.sum() >= min_n:
            rows.append(np.nonzero(sel)[0])
    # merge overlapping detections
    out = []
    for r in sorted(rows, key=len, reverse=True):
        if not any(len(set(r) & set(o)) >= 3 for o in out):
            out.append(r)
    return out


def find_lone(xy, dens_at, max_nn=30.0, sparse=3.0):
    """Dots in a sparse part of the field (expected < `sparse` per 50x50) with no neighbour within
    max_nn px: they read as dust or a speck, not as freckles."""
    if len(xy) == 0:
        return np.zeros(0, int)
    if len(xy) == 1:
        return np.array([0]) if dens_at[0] < sparse else np.zeros(0, int)
    nn, _ = _nn(xy)
    return np.nonzero((nn > max_nn) & (dens_at < sparse))[0]


def tidy_dots(D, dens, masks, kind, seed, max_iter=6):
    """Make one area's dot field fit the images (both images keep sharing it):
      1. dots cut by a garment edge in the clothed image move fully out from under it or fully under it;
      2. light-dusting areas (kind 'shoulder'): clumps of 3+ dots on a tan step or garment edge, rows of
         dots parallel to one, and lone specks are re-placed by the density (or dropped);
      3. any kind: lone specks where the field is sparse are dropped.
    Deterministic for a given seed. Returns (dots, info)."""
    rng = np.random.default_rng(int(seed) + 101)
    info = dict(moved_hem=0, dropped_hem=0, replaced_clusters=0, replaced_rows=0, dropped_lone=0)
    D, mv, dr = fit_to_clothing(D, masks)
    info["moved_hem"], info["dropped_hem"] = mv, dr
    H, W = dens.shape
    ko_b = keepout_mask(masks["vis_bare"])
    lines = masks["hem"] | masks["tan_step"] | masks["ink"]
    ldist = edt(lines)
    lam = np.where(ldist < 12, 0, dens).astype(np.float64)    # re-placed dots go by density, off the lines

    def replace(idx):
        nonlocal D
        if len(idx) == 0:
            return
        P = _sample_positions(lam, len(idx), rng)
        for k, i in enumerate(idx):
            if k < len(P):
                D[i, 0], D[i, 1] = P[k]
    for it in range(max_iter):
        changed = False
        kb = _drawn_mask_idx(D, ko_b)
        xy = D[kb, :2].astype(np.float64)
        if kind == "shoulder" and len(kb):
            for g in find_line_clusters(xy, ldist):
                order = g[np.argsort(-D[kb[g], 2])]
                replace(kb[order[1:]])                 # keep one dot of the clump, re-place the rest
                info["replaced_clusters"] += len(order) - 1
                changed = True
            for r in find_rows(xy, lines):
                replace(kb[r[2:]])                     # keep two, re-place the rest
                info["replaced_rows"] += len(r) - 2
                changed = True
        if changed:
            D, mv, dr = fit_to_clothing(D, masks)
            continue
        # lone specks in sparse parts, in each image separately (clothed shows only part of the field)
        drop = set()
        for vis in (masks["vis_bare"], masks["vis_clothed"]):
            ko = keepout_mask(vis)
            k = _drawn_mask_idx(D, ko)
            if len(k) == 0:
                continue
            xy = D[k, :2].astype(np.float64)
            da = dens[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)]
            for j in find_lone(xy, da):
                drop.add(int(k[j]))
        if drop:
            keep = np.ones(len(D), bool)
            keep[list(drop)] = False
            D = D[keep]
            info["dropped_lone"] += len(drop)
            continue
        break
    return D, info


# ----------------------------------------------------------------------------------------------
# regions and lines for the stats (derived from the images; the json polylines are not used)
# ----------------------------------------------------------------------------------------------
def build_view(view, shape, bare_img=None):
    """Density map and raw (untidied) dots for every area of a view definition. dict area -> (dens, dots)."""
    out = {}
    for name, area in view["areas"].items():
        dens = area_density(area, shape, bare_img)
        dots = sample_dots(dens, int(area["seed"]), kind=area.get("kind", "butt"), **area.get("sample", {}))
        out[name] = (dens, dots)
    return out


def _side_dist(step, side):
    """Distance (px) from a line mask, for pixels on `side` (bool) of it."""
    d = edt(step)
    return np.where(side, d, np.inf)


def view_regions(view, shape, masks=None):
    """Named stat regions per area: 'support', and for buttocks
       crescent   pale skin visible in the clothed image that reaches the tan step (the canon crescent)
       tan_near   tan skin 0-34 px past the tan step
       tan_far    tan skin more than 40 px past the tan step
       upper      polygon: top of the buttock (light sprinkle)
       mid        mid cheek: skin under the shorts 20-70 px above the hem, below 'upper'
     for shoulders: 'arm' = tan skin past the sleeve tan step. Without masks, json polygons are used."""
    regs = {}
    for name, a in view["areas"].items():
        sup, _ = area_masks(a, shape)
        regs[name] = sup
        for k in ("upper", "mid"):
            if a.get(k):
                regs[name + ":" + k] = poly_mask(shape, a[k]) & sup
        if masks is not None:
            tan = masks["tan"]
            vb, vc = masks["vis_bare"], masks["vis_clothed"]
            dstep = edt(masks["tan_step"])
            if a.get("kind", "butt") == "butt":
                # the crescent is the pale skin between the hem and the tan step: keep only the pale visible
                # components that reach the tan step below the 'upper' polygon (drops the pale waist strip above the waistband)
                cres = sup & vc & (tan < 0.5)
                _, lab = cv2.connectedComponents(cres.astype(np.uint8), connectivity=8)
                keep = [k for k in np.unique(lab[cres & (dstep <= 3)]) if k > 0]
                if a.get("upper"):          # ...and that lie below the top of the cheek ('upper' polygon)
                    ytop = float(np.mean([p[1] for p in a["upper"]]))
                    keep = [k for k in keep if np.nonzero(lab == k)[0].mean() > ytop]
                regs[name + ":crescent"] = np.isin(lab, keep) & cres
                dh = edt(masks["hem"])
                up = poly_mask(shape, a["upper"]) if a.get("upper") else np.zeros(shape, bool)
                regs[name + ":mid"] = sup & vb & masks["occ_clothed"] & (dh >= 20) & (dh <= 70) & ~up
                regs[name + ":tan_near"] = sup & vb & (tan >= 0.5) & (dstep <= 34)
                regs[name + ":tan_far"] = sup & vb & (tan >= 0.5) & (dstep > 40)
            else:
                regs[name + ":arm"] = sup & vb & (tan >= 0.5)
        elif a.get("crescent"):
            regs[name + ":crescent"] = poly_mask(shape, a["crescent"]) & sup
    return regs


def view_lines(view, masks=None, shape=None):
    """Line masks per area: hem, tan_step, ink (derived from the images, restricted to the area), plus
    the json fold / cleft polylines (fold: no dot within 3 px)."""
    out = {}
    for name, a in view["areas"].items():
        if masks is not None:
            sup, _ = area_masks(a, masks["hem"].shape)
            near = cv2.dilate(sup.astype(np.uint8), disk(30)).astype(bool)
            out[name + ":hem"] = masks["hem"] & near
            out[name + ":tan_step"] = masks["tan_step"] & near
            out[name + ":ink"] = masks["ink"] & near
        else:
            for k in ("tan_line", "hem", "outline", "sleeve_line"):
                if a.get(k):
                    out[name + ":" + k] = a[k]
        for k in ("cleft", "fold"):
            if a.get(k):
                out[name + ":" + k] = a[k]
    return out


def inhom_nn_index(xy, dens, region, n_sim=24, seed=0):
    """Nearest-neighbour index against an INHOMOGENEOUS Poisson process on the same density map:
    mean NN distance of the dots / mean NN of random points with the same count drawn from the map
    (restricted to `region`). 1 = random, < 1 clumped, > 1 even. Unlike Clark-Evans on the whole
    support, a density gradient does not read as clumping."""
    n = len(xy)
    if n < 10:
        return None
    lam = np.where(region, dens, 0).astype(np.float64)
    if lam.sum() <= 0:
        return None
    rng = np.random.default_rng(seed)
    ref = []
    for _ in range(n_sim):
        P = _sample_positions(lam, n, rng)
        ref.append(np.nanmean(_nn(P)[0]))
    return float(np.nanmean(_nn(np.asarray(xy, np.float64))[0]) / np.mean(ref))


def along_line_cv(dens, step, side, region, offset=30.0, tol=3.0, min_len=150.0):
    """Coefficient of variation of the density map sampled along a curve `offset` px from a line, on
    `side` of it (inside region). A field whose density stays flat along a tan line reads as a band.
    None when the sampled curve is shorter than `min_len` px (e.g. the short tan-line piece visible
    between the hand and the back contour in a profile: lobes of 40-60 px cannot vary 2x over that)."""
    d = edt(step)
    sel = region & side & (np.abs(d - offset) <= tol)
    v = cv2.GaussianBlur(dens.astype(np.float32), (0, 0), 4)[sel]
    if len(v) < 30 or len(v) / (2 * tol + 1) < min_len or v.mean() <= 0:
        return None
    return float(v.std() / v.mean())


def step_ratio(dens, step, side_a, region, band=12.0):
    """Mean map density 0-band px on side_a of a line / 0-band px on the other side (1 = no step)."""
    d = edt(step)
    a = region & side_a & (d <= band)
    b = region & ~side_a & (d <= band)
    if a.sum() < 30 or b.sum() < 30:
        return None
    mb = float(dens[b].mean())
    return float(dens[a].mean()) / mb if mb > 0 else None


def isolated_specks(logm, mask=None, min_drop=0.025, frac=0.25):
    """Count changed pixels darker than `min_drop` (fraction) whose 8 neighbours are all under `frac` of
    their darkening: a dot that renders as a single hard pixel."""
    dr = 1.0 - np.exp(logm.mean(-1))
    if mask is not None:
        dr = np.where(mask, dr, 0)
    nb = cv2.dilate(dr, np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], np.uint8))
    return int(((dr > min_drop) & (nb < frac * dr)).sum())


def view_stats(view, dots_by_area, densities=None, shape=None, rendered=None, masks=None):
    """Stats per area (dot list) and, if `rendered` = dict(clothed=(before, after, vis), bare=(...)) is
    given, detector-measured visible-dot numbers in the rendered images (what a viewer sees at 1x)."""
    shape = shape or tuple(view["shape"])
    regs = view_regions(view, shape, masks)
    lines = view_lines(view, masks)
    out = {}

    def sub(d, name):
        return {k.split(":", 1)[1] if ":" in k else "support": m for k, m in d.items() if k.split(":")[0] == name}
    for name, a in view["areas"].items():
        D = dots_by_area[name]
        rg, ln = sub(regs, name), sub(lines, name)
        dens = densities.get(name) if densities else None
        out[name] = stats(D, rg, ln, density=dens)
        if dens is not None:
            out[name]["expected_dots"] = float(dens.sum() / WIN_AREA)
            out[name]["density_peak"] = float(dens.max())
    if rendered:
        for img_name, (before, after, vis) in rendered.items():
            for name, a in view["areas"].items():
                for rname, m in sub(regs, name).items():
                    mm = m & vis
                    if mm.sum() < 200:
                        continue
                    det_all = detect_dots(after, mm, min_contrast=8, max_d=6)
                    det0 = detect_dots(before, mm, min_contrast=8, max_d=6)
                    if det0:   # features already there before the render (shading marks) are not freckles
                        p0 = np.array([[d["x"], d["y"]] for d in det0])
                        det = [d for d in det_all if np.min(np.hypot(p0[:, 0] - d["x"], p0[:, 1] - d["y"])) > 2.0]
                    else:
                        det = det_all
                    xy = np.array([[d["x"], d["y"]] for d in det]).reshape(-1, 2)
                    wd = window_density(xy, mm)
                    con = [d["contrast"] for d in det]
                    out[name].setdefault("visible_1x", {}).setdefault(img_name, {})[rname] = dict(
                        detected=len(det), detected_before=len(det0), area_px=int(mm.sum()),
                        mean_per50=len(det) / max(mm.sum(), 1) * WIN_AREA,
                        win_max=wd["max"], win_p90=wd["p90"], win_median=wd["median"], win_at=wd["at"],
                        d_median=float(np.median([d["d"] for d in det])) if det else None,
                        contrast_median=float(np.median(con)) if con else None,
                        contrast_p25=float(np.percentile(con, 25)) if con else None)
    return out


def hair_mask(img, grow=2):
    """Blonde hair (and its shadow tones) where it overlaps the skin areas: G/R above any skin tone
    (pale skin <= 0.85, its highlight ovals ~0.875, hair >= 0.89). Shadowed hair can fall below this:
    the views protect it with `erase_protect` polygons."""
    a = img[..., :3].astype(np.float32)
    m = (a[..., 1] / (a[..., 0] + 1e-3) > 0.885).astype(np.uint8)
    return cv2.dilate(m, disk(grow)).astype(bool) if grow else m.astype(bool)


def no_dot_polys(view):
    """Polygons where no dot may show: exclude_visible plus erase_protect (hair)."""
    return list(view.get("exclude_visible", [])) + list(view.get("erase_protect", []))


def protect_mask(view, shape):
    """Union of the view's erase_protect polygons (hair and anything else nothing may change)."""
    m = np.zeros(shape[:2], bool)
    for poly in view.get("erase_protect", []):
        m |= poly_mask(shape, poly)
    return m


def erase_view(view, clothed, bare, seed=0):
    """Remove the old body freckles inside the view's erase polygons from both images.
    Skin that was identical in both images stays identical. Never apply this to an image that already
    carries freckles14 dots: use unrender() with the saved layer, or start from the clean image."""
    H, W = bare.shape[:2]
    er = np.zeros((H, W), bool)
    for poly in view.get("erase", []):
        er |= poly_mask((H, W), poly)
    er &= ~protect_mask(view, (H, W))
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    sb = fill_small_holes(skin_mask(bare), 60, bare) & ~hair_mask(bare)
    sc = fill_small_holes(skin_mask(clothed), 60, clothed) & ~hair_mask(clothed)
    bare_c, rem_b = erase_dots(bare, er & sb, seed=seed)
    clo_c, rem_c = erase_dots(clothed, er & sc, seed=seed + 1)
    # only where the bare erase actually changed a pixel of identical skin (never touch other pixels)
    # and pixels that were exactly identical stay identical whichever image's erase touched them
    chg_b = np.abs(bare_c.astype(int) - bare[..., :3].astype(int)).max(-1) > 0
    same0 = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) == 0
    clo_c = np.where(((same & chg_b) | same0)[..., None], bare_c, clo_c)
    return clo_c, bare_c, (rem_c & ~same0) | (rem_b & same), rem_b


def check_shapes(view, clothed, bare):
    exp = tuple(view["shape"])
    if clothed.shape[:2] != bare.shape[:2]:
        raise ValueError(f"clothed {clothed.shape[:2]} and bare {bare.shape[:2]} differ in size")
    if bare.shape[:2] != exp:
        raise ValueError(f"image size {bare.shape[:2]} does not match the view's shape {exp}: the maps in "
                         f"maps/{view['name']}.json are for {exp}. Move the polygons to the new geometry "
                         f"(README 'Adapting the maps'), set 'shape', then run "
                         f"`freckles14.py maps --view ... --shape H,W`.")


def apply_view(view, clothed, bare, erase=True, maps_dir=None, dots=None, masks=None):
    """Full pipeline for one view: erase old body freckles, build (or load, if not stale) each area's
    density map, sample its dots, fit them to the images, render ONE freckle layer and multiply it into
    both images, and compute stats.
    dots: dict area -> N x 9 array to reuse a saved field instead of sampling (no refit).
    Returns dict(clothed, bare, clean_clothed, clean_bare, dots{area}, dens{area}, stats, summary, masks,
    layer, tidy{area}, ...)."""
    check_shapes(view, clothed, bare)
    shape = bare.shape[:2]
    if erase:
        cc, cb, rem_c, rem_b = erase_view(view, clothed, bare)
    else:
        cc, cb = clothed[..., :3].copy(), bare[..., :3].copy()
        rem_c = rem_b = np.zeros(shape, bool)
    if masks is None:              # (precomputed masks of the CLEAN images may be passed in)
        masks = view_masks(cc, cb, view, no_dot_polys(view))
    # sparse fields (shoulders): no cluster parent within 4 px of a hem or tan step (a clump there reads as
    # a row). Dense fields (buttocks) keep their clumps: avoiding the hem there thins the hem band.
    avoid = edt(masks["hem"] | masks["tan_step"]) < 4
    dens, dts, tidy = {}, {}, {}
    for name, a in view["areas"].items():
        dm = load_area_map(maps_dir, view, name, shape)
        dens[name] = dm if dm is not None else area_density(a, shape)
        if dots and name in dots:
            dts[name] = np.asarray(dots[name], np.float32)
            tidy[name] = dict(reused=True)
        else:
            kind = a.get("kind", "butt")
            D = sample_dots(dens[name], int(a["seed"]), kind=kind, avoid=avoid if kind == "shoulder" else None,
                            **a.get("sample", {}))
            dts[name], tidy[name] = tidy_dots(D, dens[name], masks, kind, int(a["seed"]))
    allD = np.concatenate([dts[n] for n in view["areas"]], 0) if dts else np.zeros((0, len(DOT_FIELDS)))
    res = apply_pair(cc, cb, allD, masks=masks)
    st = view_stats(view, dts, dens, shape, rendered=dict(clothed=(cc, res["clothed"], masks["vis_clothed"]),
                                                            bare=(cb, res["bare"], masks["vis_bare"])),
                    masks=masks)
    # which dots survived in each image (indices into allD); line checks on the dots actually drawn
    off = 0
    regs, lns = view_regions(view, shape, masks), view_lines(view, masks)
    tan = masks["tan"]
    dstep = edt(masks["tan_step"])
    docc = edt(masks["occ_clothed"])
    for name, a in view["areas"].items():
        n = len(dts[name])
        kb, kc = res["kept_bare"], res["kept_clothed"]
        st[name]["drawn_bare"] = int(((kb >= off) & (kb < off + n)).sum())
        st[name]["drawn_clothed"] = int(((kc >= off) & (kc < off + n)).sum())
        st[name]["tidy"] = tidy[name]
        locb = (kb[(kb >= off) & (kb < off + n)] - off).astype(int)
        locc = (kc[(kc >= off) & (kc < off + n)] - off).astype(int)
        rg = {k.split(":", 1)[1] if ":" in k else "support": m for k, m in regs.items() if k.split(":")[0] == name}
        ln = {k.split(":", 1)[1]: v for k, v in lns.items() if k.split(":")[0] == name}
        for tag, loc in (("bare", locb), ("clothed", locc)):
            sd = stats(dts[name], rg, ln, kept=loc)
            st[name]["drawn_%s_lines" % tag] = {k: dict(within3=v["within3"], within6=v["within6"],
                                                        hugging_ratio=v["hugging_ratio"], n_mid=v["n_mid"],
                                                        a_near=v["a_near"], a_mid=v["a_mid"])
                                                for k, v in sd["lines"].items()}
        D = dts[name][locb] if len(locb) else np.zeros((0, len(DOT_FIELDS)), np.float32)
        xi = np.clip(D[:, 0].astype(int), 0, shape[1] - 1)
        yi = np.clip(D[:, 1].astype(int), 0, shape[0] - 1)
        on_tan = tan[yi, xi] > 0.5
        st[name]["drawn_bare_on_tan"] = int(on_tan.sum())
        st[name]["drawn_bare_tan_reach_px"] = float(dstep[yi, xi][on_tan].max()) if on_tan.any() else 0.0
        st[name]["drawn_bare_dark_share"] = float((D[:, 5] > 0.75).mean()) if len(D) else 0.0
        sup = rg["support"]
        st[name]["inhom_nn_index"] = inhom_nn_index(D[:, :2], dens[name], sup & masks["vis_bare"],
                                                    seed=int(a["seed"]))
        # clothed image: drawn dots next to the garment edge vs a little further away (no empty strip)
        Dc = dts[name][locc] if len(locc) else np.zeros((0, len(DOT_FIELDS)), np.float32)
        vc = sup & masks["vis_clothed"]
        dd = docc[np.clip(Dc[:, 1].astype(int), 0, shape[0] - 1), np.clip(Dc[:, 0].astype(int), 0, shape[1] - 1)]
        # normalised by the map's expected count in each band, so a real density gradient is not mistaken
        # for an empty strip (the map's own step at the hem is checked separately by map_step_hem)
        a_near = float(dens[name][vc & (docc < 6)].sum()) / 2500.0
        a_mid = float(dens[name][vc & (docc >= 6) & (docc < 20)].sum()) / 2500.0
        n_near, n_mid = float((dd < 6).sum()), float(((dd >= 6) & (dd < 20)).sum())
        st[name]["clothed_hem_band_ratio"] = ((n_near / a_near) / (n_mid / a_mid)
                                             if a_near >= 15 and a_mid >= 15 and n_mid >= 5 else None)
        st[name]["clothed_hem_band_expected"] = [round(a_near, 1), round(a_mid, 1)]
        st[name]["clothed_hem_band_counts"] = [int(n_near), int(n_mid)]
        # map shape against the lines: steps across them, and flatness along the tan step
        reg_b = sup & masks["vis_bare"]
        st[name]["map_step_hem"] = step_ratio(dens[name], masks["hem"] & sup, masks["vis_clothed"], reg_b)
        st[name]["map_step_tan"] = step_ratio(dens[name], masks["tan_step"] & sup, tan < 0.5, reg_b)
        st[name]["map_cv_along_tan_pale30"] = along_line_cv(dens[name], masks["tan_step"] & sup, tan < 0.5, reg_b)
        st[name]["map_cv_along_tan_tan30"] = along_line_cv(dens[name], masks["tan_step"] & sup, tan >= 0.5, reg_b)
        off += n
    summary = {n: dict(dots=st[n]["count"], drawn_bare=st[n]["drawn_bare"], drawn_clothed=st[n]["drawn_clothed"],
                       visible_1x=st[n].get("visible_1x")) for n in view["areas"]}
    return dict(clothed=res["clothed"], bare=res["bare"], clean_clothed=cc, clean_bare=cb, dots=dts, dens=dens,
                stats=st, summary=summary, masks=masks, removed_clothed=rem_c, removed_bare=rem_b,
                alpha_clothed=res["alpha_clothed"], alpha_bare=res["alpha_bare"], layer=res["layer"],
                tidy=tidy)


# acceptance thresholds (README "Acceptance checks"); visible numbers are the 1x detector's
ACCEPT = dict(
    butt_crescent_mean=(28.0, 45.0),      # clothed crescent, visible dots / 50x50 (comic 25-37)
    butt_crescent_winmax=60.0,            # densest 50x50 window in the clothed crescent
    butt_mid_mean=(11.0, 24.0),           # bare, mid cheek (between the crescent and the top)
    butt_upper_mean=(3.0, 9.0),           # bare, top of the buttock (spec: light sprinkle 3-8)
    butt_tan_near=(12.0, 25.0),           # bare, 0-34 px onto the tan (comic 15-25)
    butt_tan_far_max=10.0,                # bare, > 40 px onto the tan
    butt_pair_tan_near_ratio=0.30,        # back view: the two cheeks' tan_near within +-30%
    dot_d_median=(1.8, 2.8),              # visible half-max diameter px (comic 1.95-2.26)
    contrast_pale=(25.0, 40.0),           # visible peak luminance drop, clothed crescent (pale) (comic 27-32)
    contrast_tan_over_pale=(0.6, 0.85),   # tan_near / crescent contrast, mean over the view (comic 0.75-0.82)
    contrast_tan_over_pale_each=(0.5, 1.05),  # ... per cheek (sanity range; one cheek's median is noisy)
    inhom_nn=(0.75, 1.15),                # NN index vs Poisson on the same map: random to a little clumped
    inhom_nn_shoulder=(0.55, 1.15),
    touching_share=(0.08, 0.50),          # dense crescent: many touching / in small clumps
    hugging_max=1.8,                      # drawn dots within 6 px of a hem / tan step / ink line vs 6-24 px
    stencil_max=0.75,                     # density iso-lines vs hem / tan step (1 = parallel, ~0.64 unrelated)
    map_step=(0.8, 1.25),                 # map density 0-12 px either side of a hem or tan step
    cv_along_tan_min=0.35,                # map density 30 px above the tan step must vary along it
    hem_band_min=0.8,                     # clothed: drawn dots 0-6 px from a garment edge vs 6-20 px
    butt_on_tan_min=5,                    # the field carries onto the tan below the crescent
    shoulder_mean_max=12.0,               # light dusting (bare, visible / 50x50)
    shoulder_winmax=25.0,
    shoulder_drawn_min=6,
    shoulder_on_tan_min=3,                # carries across the sleeve tan line ...
    shoulder_tan_reach_min=15.0,          # ... at least this far past it (px)
    shoulder_dark_share_max=0.20,
)


def acceptance(view, res, clothed_in=None, bare_in=None):
    """Pass/fail list for one apply_view() result. Each item: dict(area, check, value, limit, ok).
    With the input images, also checks that nothing changed outside the erase polygons and the
    freckle supports (the face and every other part of the art stay byte-identical), that nothing
    changed inside erase_protect (hair), and that skin identical in both inputs is identical in both
    outputs."""
    A = ACCEPT
    out = []

    def add(area, check, value, limit, ok):
        out.append(dict(area=area, check=check, value=None if value is None else round(float(value), 3),
                        limit=limit, ok=bool(ok)))

    def rng(area, check, v, lim):
        add(area, check, v, list(lim), v is not None and lim[0] <= v <= lim[1])

    def rngv(area, check, r, lim):
        """A visible-count mean against a range. A small region (under 4 windows, e.g. a profile's top of
        the cheek) holds only a handful of dots, so there the count may miss the range by 2 Poisson sigma."""
        v, n, A_ = r["mean_per50"], r["detected"], max(r["area_px"], 1)
        lo, hi = lim[0] * A_ / WIN_AREA, lim[1] * A_ / WIN_AREA
        tol = 2.0 if A_ < 4 * WIN_AREA else 0.0
        ok = (lo - tol * np.sqrt(max(lo, 1.0))) <= n <= (hi + tol * np.sqrt(max(hi, 1.0)))
        add(area, check + ("" if tol == 0 else " (small region, 2 sigma)"), v, list(lim), ok)

    st = res["stats"]
    masks = res.get("masks")
    tidy_all = res.get("tidy", {})
    shape = res["bare"].shape[:2]
    dstep = edt(masks["tan_step"]) if masks is not None else None
    lines_all = (masks["hem"] | masks["tan_step"] | masks["ink"]) if masks is not None else None
    ldist = edt(lines_all) if masks is not None else None
    tan_near_vals = {}
    tan_pale_vals = []
    for name, a in view["areas"].items():
        s1 = st[name]
        vis = s1.get("visible_1x", {})
        kind = a.get("kind", "butt")
        for tag in ("bare", "clothed"):
            for ln, v in s1.get("drawn_%s_lines" % tag, {}).items():
                if ln in ("cleft", "fold") or (tag == "bare" and ln == "hem"):
                    continue          # the bare image has no hem; the clothed hem check is hem_band
                h = v["hugging_ratio"]
                if h is not None and v["within6"] >= 5:      # fewer dots than that are no evidence of a row
                    # 2 Poisson sigma of slack on the near count (a profile's hem holds ~20 dots)
                    lim_n = A["hugging_max"] * v["n_mid"] * v["a_near"] / max(v["a_mid"], 1e-6)
                    ok = h <= A["hugging_max"] or v["within6"] <= lim_n + 2.0 * np.sqrt(max(lim_n, 1.0))
                    add(name, "hugging_ratio_drawn_%s:%s" % (tag, ln), h, A["hugging_max"], ok)
        for ln, v in s1.get("lines", {}).items():
            if ln in ("hem", "tan_step") and v.get("stencil_field") is not None and v["stencil_field"] == v["stencil_field"]:
                add(name, "stencil_field:" + ln, v["stencil_field"], A["stencil_max"],
                    v["stencil_field"] <= A["stencil_max"])
            if ln == "fold":
                add(name, "dots_within_3px_of_fold", v["within3"], 0, v["within3"] == 0)
        nn_i = s1.get("inhom_nn_index")
        if nn_i is not None and s1.get("drawn_bare", 0) >= 40:
            rng(name, "inhom_nn_index", nn_i, A["inhom_nn"] if kind == "butt" else A["inhom_nn_shoulder"])
        hb = s1.get("clothed_hem_band_ratio")
        if hb is not None:
            # 2 Poisson sigma of slack on the near-band count (a profile's band holds only ~20 dots)
            (e_near, e_mid), (c_near, c_mid) = s1["clothed_hem_band_expected"], s1["clothed_hem_band_counts"]
            want = A["hem_band_min"] * e_near * c_mid / max(e_mid, 1e-6)
            ok = hb >= A["hem_band_min"] or c_near >= want - 2.0 * np.sqrt(max(want, 1.0))
            add(name, "clothed_hem_band_ratio", hb, A["hem_band_min"], ok)
        if kind == "butt":
            for k in ("map_step_hem", "map_step_tan"):
                if s1.get(k) is not None:
                    rng(name, k, s1[k], A["map_step"])
            cv = s1.get("map_cv_along_tan_pale30")
            if cv is not None:
                add(name, "map_cv_along_tan_pale30", cv, A["cv_along_tan_min"], cv >= A["cv_along_tan_min"])
            c = vis.get("clothed", {}).get("crescent")
            if c:
                rngv(name, "visible_crescent_clothed_mean_per50", c, A["butt_crescent_mean"])
                if c["win_max"]:
                    add(name, "visible_crescent_clothed_win_max", c["win_max"], A["butt_crescent_winmax"],
                        c["win_max"] <= A["butt_crescent_winmax"])
                rng(name, "visible_crescent_clothed_d_median", c["d_median"], A["dot_d_median"])
                rng(name, "visible_crescent_clothed_contrast_pale", c["contrast_median"], A["contrast_pale"])
            tn = vis.get("bare", {}).get("tan_near")
            if tn:
                rngv(name, "visible_tan_near_bare_mean_per50", tn, A["butt_tan_near"])
                tan_near_vals[name] = tn["mean_per50"]
                if c and tn.get("contrast_median") and c.get("contrast_median"):
                    # one cheek's median is noisy (detections merge more in the denser crescent): each cheek
                    # gets a sanity range, the mean over the view's buttocks the comic range
                    r_tp = tn["contrast_median"] / c["contrast_median"]
                    tan_pale_vals.append(r_tp)
                    rng(name, "contrast_tan_over_pale", r_tp, A["contrast_tan_over_pale_each"])
            tf = vis.get("bare", {}).get("tan_far")
            if tf:
                rngv(name, "visible_tan_far_bare_mean_per50", tf, (0.0, A["butt_tan_far_max"]))
            for rn, key in (("upper", "butt_upper_mean"), ("mid", "butt_mid_mean")):
                u = vis.get("bare", {}).get(rn)
                if u:
                    rngv(name, "visible_%s_bare_mean_per50" % rn, u, A[key])
            ts = s1["regions"].get("crescent", {}).get("touching_share")
            if ts is not None:
                rng(name, "touching_share_crescent", ts, A["touching_share"])
            add(name, "drawn_bare_on_tan", s1.get("drawn_bare_on_tan"), A["butt_on_tan_min"],
                s1.get("drawn_bare_on_tan", 0) >= A["butt_on_tan_min"])
        else:
            b = vis.get("bare", {}).get("support")
            if b:
                add(name, "visible_bare_mean_per50", b["mean_per50"], A["shoulder_mean_max"],
                    b["mean_per50"] <= A["shoulder_mean_max"])
                add(name, "visible_bare_win_max", b["win_max"], A["shoulder_winmax"],
                    b["win_max"] <= A["shoulder_winmax"])
            add(name, "drawn_bare", s1.get("drawn_bare"), A["shoulder_drawn_min"],
                s1.get("drawn_bare", 0) >= A["shoulder_drawn_min"])
            if a.get("arm_visible", True):
                add(name, "drawn_bare_on_tan", s1.get("drawn_bare_on_tan"), A["shoulder_on_tan_min"],
                    s1.get("drawn_bare_on_tan", 0) >= A["shoulder_on_tan_min"])
                add(name, "drawn_bare_tan_reach_px", s1.get("drawn_bare_tan_reach_px"),
                    A["shoulder_tan_reach_min"], s1.get("drawn_bare_tan_reach_px", 0) >= A["shoulder_tan_reach_min"])
            # (a front shoulder shows ~10 dots: two dark ones are allowed whatever the share)
            n_dr, sh_d = s1.get("drawn_bare", 0), s1.get("drawn_bare_dark_share", 1)
            add(name, "drawn_bare_dark_share", sh_d, A["shoulder_dark_share_max"],
                sh_d <= A["shoulder_dark_share_max"] or round(sh_d * n_dr) <= 2)
            # the light dusting must not clump on a line, form a row, or leave lone specks
            if masks is not None:
                D = res["dots"][name]
                for tag, key in (("bare", "vis_bare"), ("clothed", "vis_clothed")):
                    k = _drawn_mask_idx(D, keepout_mask(masks[key]))
                    xy = D[k, :2].astype(np.float64) if len(k) else np.zeros((0, 2))
                    nc = len(find_line_clusters(xy, ldist)) if len(xy) else 0
                    nr = len(find_rows(xy, lines_all)) if len(xy) else 0
                    da = res["dens"][name][np.clip(xy[:, 1].astype(int), 0, shape[0] - 1),
                                           np.clip(xy[:, 0].astype(int), 0, shape[1] - 1)] if len(xy) else np.zeros(0)
                    nl = len(find_lone(xy, da))
                    add(name, "clumps_on_lines_%s" % tag, nc, 0, nc == 0)
                    add(name, "rows_along_lines_%s" % tag, nr, 0, nr == 0)
                    add(name, "lone_specks_%s" % tag, nl, 0, nl == 0)
    if len(tan_pale_vals) >= 2:          # (a profile has one cheek: its per-cheek sanity range applies)
        m = float(np.mean(tan_pale_vals))
        rng("view", "contrast_tan_over_pale_mean", m, A["contrast_tan_over_pale"])
    if len(tan_near_vals) == 2:
        v = list(tan_near_vals.values())
        r = abs(v[0] - v[1]) / max(min(v), 1e-6)
        add("view", "tan_near_left_right_diff", r, A["butt_pair_tan_near_ratio"], r <= A["butt_pair_tan_near_ratio"])
    if "layer" in res:
        n_iso = isolated_specks(res["layer"], masks["vis_bare"] if masks is not None else None)
        add("view", "isolated_one_pixel_specks", n_iso, 0, n_iso == 0)
    if clothed_in is not None and bare_in is not None:
        H, W = bare_in.shape[:2]
        allowed = np.zeros((H, W), bool)
        for poly in view.get("erase", []):
            allowed |= poly_mask((H, W), poly)
        for a in view["areas"].values():
            allowed |= area_masks(a, (H, W))[0]
        prot = protect_mask(view, (H, W))
        for nm, before, after in (("clothed", clothed_in, res["clothed"]), ("bare", bare_in, res["bare"])):
            ch = np.abs(before[..., :3].astype(int) - after[..., :3].astype(int)).max(-1) > 0
            add("view", "changed_px_outside_areas_" + nm, int((ch & ~allowed).sum()), 0, not (ch & ~allowed).any())
            if prot.any():
                add("view", "changed_px_in_erase_protect_" + nm, int((ch & prot).sum()), 0, not (ch & prot).any())
        same0 = np.abs(clothed_in[..., :3].astype(int) - bare_in[..., :3].astype(int)).max(-1) == 0
        diff = np.abs(res["clothed"].astype(int) - res["bare"].astype(int)).max(-1) > 0
        add("view", "identical_before_differ_after_px", int((same0 & diff).sum()), 0, not (same0 & diff).any())
    return out


def apply_pair(clothed, bare, dots, masks=None, view=None, clear_px=None, tan_strength=None):
    """Render ONE freckle layer from the bare image's skin and lines, and multiply it into the bare
    image and into the clothed image wherever the clothed image shows that skin. Skin visible in both
    images therefore gets identical pixels; garments simply cover the rest (fit_to_clothing() makes
    sure no dot is cut by a garment edge). Returns dict(clothed, bare, kept_clothed, kept_bare,
    alpha_clothed, alpha_bare, layer)."""
    if masks is None:
        masks = view_masks(clothed, bare, view, no_dot_polys(view) if view else None)
    logm, alpha, kept = render_layer(bare.shape, dots, masks["vis_bare"], masks["tan"], clear_px, tan_strength)
    vb, vc = masks["vis_bare"], masks["vis_clothed"]
    ob = apply_layer(bare, logm, vb)
    oc = apply_layer(clothed, logm, vc)
    kc = []
    for i in kept:
        m, x0, y0, foot = dot_footprint(dots[i])
        n, hit = _footprint_hits(foot, x0, y0, vc)
        if hit > 0:
            kc.append(i)
    return dict(clothed=oc, bare=ob, kept_clothed=np.array(kc, int), kept_bare=kept,
                alpha_clothed=alpha * vc, alpha_bare=alpha * vb, layer=(logm * vb[..., None]).astype(np.float32))


def save_layer(path, layer):
    """Save a freckle layer (log multiplier) compactly: only its bounding box, float32, compressed."""
    nz = np.nonzero(np.abs(layer).max(-1) > 0)
    if len(nz[0]) == 0:
        y0 = y1 = x0 = x1 = 0
    else:
        y0, y1, x0, x1 = nz[0].min(), nz[0].max() + 1, nz[1].min(), nz[1].max() + 1
    np.savez_compressed(path, layer=layer[y0:y1, x0:x1], box=np.array([y0, y1, x0, x1]),
                        shape=np.array(layer.shape))


def load_layer(path):
    z = np.load(path)
    L = np.zeros(tuple(z["shape"]), np.float32)
    y0, y1, x0, x1 = z["box"]
    L[y0:y1, x0:x1] = z["layer"]
    return L


# ----------------------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------------------
def save_area_map(dens, maps_dir, view, name, shape):
    base = os.path.join(maps_dir, f"{view['name']}_{name}")
    save_density(dens, base + ".png")
    with open(base + ".hash", "w") as f:
        f.write(area_hash(view["areas"][name], shape) + "\n")


def _cli(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Taylor freckles v14b (spec 8).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("apply", help="erase old body freckles and apply a view's field to clothed+bare")
    a.add_argument("--view", required=True, help="front|herleft|herright|back or path to a view json")
    a.add_argument("--clothed", required=True, help="clothed image WITHOUT freckles14 dots")
    a.add_argument("--bare", required=True, help="bare image WITHOUT freckles14 dots")
    a.add_argument("--out-clothed", required=True)
    a.add_argument("--out-bare", required=True)
    a.add_argument("--no-erase", action="store_true", help="the inputs have no old body freckles")
    a.add_argument("--maps", default=None, help="use saved density maps (maps/<view>_<area>.npy) when their "
                   "fingerprint matches the view json; stale maps are rebuilt")
    a.add_argument("--stats", default=None, help="write stats json here")
    a.add_argument("--dots", default=None, help="write the dot field json here")
    a.add_argument("--dots-in", default=None, help="reuse a saved dot field json instead of sampling")
    a.add_argument("--layer", default=None, help="write the freckle layer (.npz) here, for `unrender`")
    a.add_argument("--out-clean-clothed", default=None, help="also write the freckle-free clothed image")
    a.add_argument("--out-clean-bare", default=None, help="also write the freckle-free bare image")
    m = sub.add_parser("maps", help="rebuild density maps for a view from its json")
    m.add_argument("--view", required=True)
    m.add_argument("--shape", default=None, help="H,W (default from the view json)")
    m.add_argument("--out", default=os.path.join(HERE, "maps"))
    s = sub.add_parser("stats", help="map-level stats of a dot json against a view's regions")
    s.add_argument("--view", required=True)
    s.add_argument("--dots", required=True)
    s.add_argument("--clothed", default=None, help="the CLEAN clothed image: derive hem / tan step / crescent "
                   "regions from the images (without both images only the json polygons are used)")
    s.add_argument("--bare", default=None, help="the CLEAN bare image")
    e = sub.add_parser("erase", help="erase dots inside a polygon (never on an image with freckles14 dots)")
    e.add_argument("--img", required=True)
    e.add_argument("--poly", required=True, help="json list of [x,y]")
    e.add_argument("--out", required=True)
    u = sub.add_parser("unrender", help="remove the freckles14 layer from an output image (exact to +-1)")
    u.add_argument("--img", required=True)
    u.add_argument("--layer", required=True, help="the .npz written by apply --layer")
    u.add_argument("--which", choices=["bare", "clothed"], required=True)
    u.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "maps":
        view = load_view(args.view)
        H, W = (int(v) for v in (args.shape.split(",") if args.shape else view["shape"]))
        os.makedirs(args.out, exist_ok=True)
        for name, area in view["areas"].items():
            dens = area_density(area, (H, W))
            save_area_map(dens, args.out, view, name, (H, W))
            print(name, "expected dots %.1f" % (dens.sum() / WIN_AREA), "peak %.1f" % dens.max())
        return 0
    if args.cmd == "erase":
        img = load_rgb(args.img)
        poly = json.loads(args.poly)
        clean, rem = erase_dots(img, poly_mask(img.shape, poly))
        save_rgb(clean, args.out)
        print("removed px", int(rem.sum()))
        return 0
    if args.cmd == "unrender":
        img = load_rgb(args.img)
        z = np.load(args.layer)
        layer = load_layer(args.layer)
        mask = z["vis_" + args.which] if ("vis_" + args.which) in z.files else None
        if mask is not None:
            full = np.zeros(layer.shape[:2], bool)
            y0, y1, x0, x1 = z["box"]
            full[y0:y1, x0:x1] = mask
            mask = full
        save_rgb(unrender(img, layer, mask), args.out)
        return 0
    if args.cmd == "stats":
        view = load_view(args.view)
        with open(args.dots) as f:
            j = json.load(f)
        if isinstance(j, list):                       # a bare list: treat as the view's only area
            j = {next(iter(view["areas"])): j}
        dots = {k: dots_from_json(v) for k, v in j.items()}
        dens = {k: area_density(view["areas"][k], tuple(view["shape"])) for k in dots}
        masks = None
        if args.clothed and args.bare:
            cimg, bimg = load_rgb(args.clothed), load_rgb(args.bare)
            check_shapes(view, cimg, bimg)
            masks = view_masks(cimg[..., :3], bimg[..., :3], view, no_dot_polys(view))
        print(json.dumps(view_stats(view, dots, dens, tuple(view["shape"]), masks=masks) if masks is not None
                         else view_stats(view, dots, dens), indent=1, default=float))
        return 0
    if args.cmd == "apply":
        view = load_view(args.view)
        cin, bin_ = load_rgb(args.clothed), load_rgb(args.bare)
        dots_in = None
        if args.dots_in:
            with open(args.dots_in) as f:
                dots_in = {k: dots_from_json(v) for k, v in json.load(f).items()}
        res = apply_view(view, cin, bin_, erase=not args.no_erase, maps_dir=args.maps, dots=dots_in)
        res["stats"]["acceptance"] = acceptance(view, res, cin, bin_)
        bad = [c for c in res["stats"]["acceptance"] if not c["ok"]]
        print("acceptance: %d checks, %d failed" % (len(res["stats"]["acceptance"]), len(bad)))
        for c in bad:
            print("  FAIL", c)
        save_rgb(res["clothed"], args.out_clothed)
        save_rgb(res["bare"], args.out_bare)
        if args.out_clean_clothed:
            save_rgb(res["clean_clothed"], args.out_clean_clothed)
        if args.out_clean_bare:
            save_rgb(res["clean_bare"], args.out_clean_bare)
        if args.layer:
            L = res["layer"]
            nz = np.nonzero(np.abs(L).max(-1) > 0)
            y0, y1, x0, x1 = ((nz[0].min(), nz[0].max() + 1, nz[1].min(), nz[1].max() + 1) if len(nz[0])
                              else (0, 0, 0, 0))
            np.savez_compressed(args.layer, layer=L[y0:y1, x0:x1], box=np.array([y0, y1, x0, x1]),
                                shape=np.array(L.shape), vis_bare=res["masks"]["vis_bare"][y0:y1, x0:x1],
                                vis_clothed=res["masks"]["vis_clothed"][y0:y1, x0:x1])
        if args.stats:
            with open(args.stats, "w") as f:
                json.dump(res["stats"], f, indent=1, default=float)
        if args.dots:
            with open(args.dots, "w") as f:
                json.dump({k: dots_to_json(v) for k, v in res["dots"].items()}, f)
        print(json.dumps(res["summary"], indent=1, default=float))
        return 0


if __name__ == "__main__":
    sys.exit(_cli())
