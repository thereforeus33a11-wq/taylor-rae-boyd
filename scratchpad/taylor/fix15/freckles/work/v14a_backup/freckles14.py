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
    "mult_dark": [0.70, 0.61, 0.555],   # darkest cores on pale skin, full coverage (~#AA7E63 on #F3CFB2)
    "mult_typ": [0.785, 0.72, 0.68],    # typical cores                          (~#BF9579)
    "mult_faint": [0.885, 0.85, 0.825], # faint dots                             (~#D7B093)
    "tone_mix": [0.24, 0.46, 0.30],     # share of dark / typical / faint dots
    "tan_strength": 0.5,               # contrast on tan relative to pale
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
    "clear_px": 2.0,                   # dots stay this far from ink, cleft, clothing, rim band
}


def _load_cal():
    p = os.path.join(HERE, "calibration.json")
    if os.path.exists(p):
        try:
            with open(p) as f:
                j = json.load(f)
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
    a = img[..., :3].astype(np.float32)
    L = lum(a)
    if pre_blur > 0:
        L = cv2.GaussianBlur(L, (0, 0), pre_blur)
    if bg_r is None:
        bg_r = int(math.ceil(max_d)) + 1
    k = 2 * bg_r + 1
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
        # restore a trace of grain so the filled spot is not glassy
        ring = cv2.dilate(hole.astype(np.uint8), disk(4)).astype(bool) & ~hole & region & ~prot
        sd = float(np.std(resid[ring][:, 0])) if ring.any() else 0.0
        grain = cv2.GaussianBlur(rng.standard_normal(region.shape).astype(np.float32), (0, 0), 0.7)
        grain *= min(sd, 2.0) * 0.6
        fill = bgc + resid_f + grain[..., None]
        out = np.where(hole[..., None], fill, out)
        removed |= hole
    clean = np.clip(np.round(out), 0, 255).astype(np.uint8)
    if return_dots:
        return clean, removed, found_all
    return clean, removed


# ----------------------------------------------------------------------------------------------
# density field
# ----------------------------------------------------------------------------------------------
def density_field(shape, region, dense=None, peak=None, floor=None, falloff=80.0, shape_p=1.25,
                  falloff_jitter=0.35, warp_px=14.0, warp_scale=55.0, noise_amp=0.30, noise_scale=45.0,
                  extent=None, extent_fade=28.0, fold=None, fold_gap=10.0, fold_fade=22.0,
                  cleft=None, cleft_fade=70.0, cleft_min=0.45, seed=0, kind="butt"):
    """Expected dots per 50x50 px at every pixel (float32). In the dense crescent the 1x detector sees
    ~55-65% of them as separate dots (neighbours merge, the faintest specks drop out), so peak 55-66
    gives the comic's ~28-40 visible.

    region   bool mask, hard support (the silhouette/cleft simply cut the field here)
    dense    the dense zone: bool mask, or polyline [(x,y,halfwidth),...] (tapered capsule), or a list
             of such polylines. Density is `peak` inside it and falls off with distance.
    falloff  e-folding distance (px) of the fall-off; it is varied +-falloff_jitter by smooth noise and
             the distance itself is measured in noise-warped coordinates (warp_px), so iso-lines wiggle
             and never run parallel to a tan line or a hem.
    floor    density far from the dense zone (light sprinkle)
    extent   optional bool mask: the field fades to 0 over `extent_fade` px (noise-modulated) outside it
    fold     optional polyline: no field within fold_gap px of it, fading in over fold_fade px
    cleft    optional polyline: density thins toward it to cleft_min x at the cleft over cleft_fade px
    noise_amp  multiplicative low-frequency patchiness (lognormal, +-)
    """
    H, W = shape[:2]
    if peak is None:
        peak = CAL["butt_peak"] if kind == "butt" else CAL["shoulder_peak"]
    if floor is None:
        floor = CAL["butt_floor"] if kind == "butt" else CAL["shoulder_floor"]
    region = region.astype(bool)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n1 = value_noise((H, W), warp_scale, seed + 11, octaves=2)
    n2 = value_noise((H, W), warp_scale, seed + 12, octaves=2)
    n3 = value_noise((H, W), warp_scale * 1.3, seed + 13, octaves=2)
    n4 = value_noise((H, W), noise_scale, seed + 14, octaves=3)
    n5 = value_noise((H, W), noise_scale * 0.8, seed + 15, octaves=2)

    # distance to the dense zone, in warped coordinates
    if dense is None:
        D = np.full((H, W), 1e4, np.float32)
    else:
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
        mx = (xx + warp_px * n1).astype(np.float32)
        my = (yy + warp_px * n2).astype(np.float32)
        D = cv2.remap(D0, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lam = falloff * np.exp(falloff_jitter * n3)
    g = np.exp(-np.power(np.maximum(D, 0) / lam, shape_p))
    dens = floor + (peak - floor) * g
    dens = dens * np.exp(noise_amp * n4)

    if cleft is not None:
        dc = dist_to_polyline((H, W), cleft)
        dc = dc * np.exp(0.25 * n5)
        dens *= cleft_min + (1 - cleft_min) * smoothstep(0, cleft_fade, dc)
    if extent is not None:
        dout = edt(extent.astype(bool))           # distance outside the extent
        fw = extent_fade * np.exp(0.45 * n5)
        dens *= np.where(extent, 1.0, np.exp(-(dout / np.maximum(fw, 3)) ** 2 * 2.2))
    if fold is not None:
        df = dist_to_polyline((H, W), fold)
        dens *= smoothstep(fold_gap, fold_gap + fold_fade * np.exp(0.3 * n2), df)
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
    s = flat.sum()
    if n <= 0 or s <= 0:
        return np.zeros((0, 2))
    idx = rng.choice(flat.size, size=n, p=flat / s)
    ys, xs = np.divmod(idx, lam.shape[1])
    return np.stack([xs + rng.random(n), ys + rng.random(n)], 1)


def sample_dots(density, seed, loose_frac=None, loose_frac_dense=None, cluster_mean=None, cluster_sigma=None,
                size_median=None, size_sigma_log=None, size_min=None, size_max=None,
                size_density_gain=None, tone_mix=None, min_sep_factor=None, oversample=1.10,
                size_scale=1.0):
    """Clumped inhomogeneous point process following `density` (expected dots per 50x50 px).

    A share `loose_frac` of the dots is placed independently; the rest come in clusters (Thomas
    process: a parent drawn from the density, 1 + Poisson(cluster_mean-1) children, Gaussian spread
    of cluster_sigma px). Centres closer than min_sep_factor*(r1+r2) are rejected, so dots may touch
    or overlap a little but never stack into a blob. Returns an (N, 9) float array with columns
    DOT_FIELDS: x, y, d (visible diameter px), aspect, angle, tone (0..1 strength class mix),
    hue (-1..1 grey-brown..reddish), lobes (0-2 irregular side lobes), lobe_seed.
    """
    rng = np.random.default_rng(seed)
    p = lambda v, k: CAL[k] if v is None else v
    loose_frac = p(loose_frac, "loose_frac")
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
    lf_dense = CAL.get("loose_frac_dense", loose_frac) if loose_frac_dense is None else loose_frac_dense
    pk = max(float(dens.max()), 1e-6)
    lf = loose_frac + (lf_dense - loose_frac) * np.clip(dens / pk, 0, 1) ** 1.5
    lam_l = lam * lf * oversample
    lam_c = lam * (1 - lf) * oversample
    n_loose = rng.poisson(lam_l.sum())
    n_par = rng.poisson(lam_c.sum() / cluster_mean)
    pts = [_sample_positions(lam_l, n_loose, rng)]
    par = _sample_positions(lam_c, n_par, rng)
    kids = []
    for (px, py) in par:
        k = 1 + rng.poisson(max(cluster_mean - 1, 0))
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
    d = np.clip(np.where(tone < 0.25, d * 0.82, d), size_min, size_max)   # faint specks are smaller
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
    return [dict(zip(DOT_FIELDS, [round(float(v), 3) for v in row])) for row in dots]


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
    m = cv2.GaussianBlur(m, (0, 0), 0.45)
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


def render(img, dots, visible_mask, tan, clear_px=None, tan_strength=None, extra_lines=None, ss=8,
           return_layers=False, opacity=1.0):
    """Multiply the dots onto `img`.

    visible_mask  bool, skin where dots may show (not clothing, ink, rim band, hair, background)
    tan           float tan-ness map in [0,1] (1 = tan) or bool; dots show at tan_strength on tan
    clear_px      dots whose footprint comes within clear_px of a non-visible pixel / line are dropped
                  whole (never clipped against a hem or outline)
    Returns (out uint8, alpha float32 [, kept indices]).
    """
    if tan_strength is None:
        tan_strength = CAL["tan_strength"]
    H, W = visible_mask.shape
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
    out = img[..., :3].astype(np.float32) * np.exp(logm)
    out = np.clip(np.round(out), 0, 255).astype(np.uint8)
    if return_layers:
        return out, alpha, np.array(kept, int)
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
        r = dict(within3=int((dv < 3).sum()), within6=int((dv < 6).sum()), hugging_ratio=hug)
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
    support, extent = area_masks(area, shape, bare_img)
    p = dict(area.get("params", {}))
    dense = area.get("dense")
    return density_field(shape, support, dense=dense, extent=extent, fold=area.get("fold"),
                         cleft=area.get("cleft"), seed=int(area["seed"]), kind=area.get("kind", "butt"), **p)


def load_view(path_or_name):
    p = path_or_name
    if not os.path.exists(p):
        p = os.path.join(HERE, "maps", path_or_name + ".json")
    with open(p) as f:
        return json.load(f)


def view_masks(clothed, bare, view=None, exclude_polys=None):
    """visible masks for both images, a shared tan map and the line masks.
    Skin that shows in both images uses identical masks there."""
    H, W = bare.shape[:2]
    skin_b = skin_mask(bare)
    skin_c = skin_mask(clothed)
    tan = tan_map(bare, skin_b)
    lines_b = line_mask(bare)
    lines_c = line_mask(clothed) | lines_b
    vis_b = skin_b & ~lines_b & ~hair_mask(bare, 1)
    vis_c = skin_c & ~lines_c & skin_b & ~hair_mask(clothed, 1)
    for ex in (exclude_polys or []):
        pm = poly_mask((H, W), ex)
        vis_b &= ~pm
        vis_c &= ~pm
    return dict(vis_bare=vis_b, vis_clothed=vis_c, tan=tan, lines_bare=lines_b, lines_clothed=lines_c)


def build_view(view, shape, bare_img=None):
    """Density map and dots for every area of a view definition. Returns dict area -> (dens, dots)."""
    out = {}
    for name, area in view["areas"].items():
        dens = area_density(area, shape, bare_img)
        dots = sample_dots(dens, int(area["seed"]), **area.get("sample", {}))
        out[name] = (dens, dots)
    return out


def view_regions(view, shape):
    """Named stat regions of a view: per area its support, plus 'crescent' and 'upper' when defined."""
    regs = {}
    for name, a in view["areas"].items():
        sup, _ = area_masks(a, shape)
        regs[name] = sup
        for k in ("crescent", "upper"):
            if a.get(k):
                regs[name + ":" + k] = poly_mask(shape, a[k]) & sup
    return regs


def view_lines(view):
    out = {}
    for name, a in view["areas"].items():
        for k in ("tan_line", "hem", "cleft", "fold", "outline", "sleeve_line"):
            if a.get(k):
                out[name + ":" + k] = a[k]
    return out


def view_stats(view, dots_by_area, densities=None, shape=None, rendered=None, visible=None):
    """Stats per area (dot list) and, if `rendered` = dict(clothed=(before, after, vis), bare=(...)) is
    given, detector-measured visible-dot numbers in the rendered images (what a viewer sees at 1x)."""
    shape = shape or tuple(view["shape"])
    regs = view_regions(view, shape)
    lines = view_lines(view)
    out = {}
    for name, a in view["areas"].items():
        D = dots_by_area[name]
        rg = {k.split(":", 1)[1] if ":" in k else "support": m for k, m in regs.items() if k.split(":")[0] == name}
        ln = {k.split(":", 1)[1]: v for k, v in lines.items() if k.split(":")[0] == name}
        dens = densities.get(name) if densities else None
        out[name] = stats(D, rg, ln, density=dens)
        if dens is not None:
            out[name]["expected_dots"] = float(dens.sum() / WIN_AREA)
            out[name]["density_peak"] = float(dens.max())
    if rendered:
        for img_name, (before, after, vis) in rendered.items():
            for name, a in view["areas"].items():
                rg = {k.split(":", 1)[1] if ":" in k else "support": m for k, m in regs.items()
                      if k.split(":")[0] == name}
                for rname, m in rg.items():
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
                        detected=len(det), detected_before=len(det0),
                        mean_per50=len(det) / max(mm.sum(), 1) * WIN_AREA,
                        win_max=wd["max"], win_p90=wd["p90"], win_median=wd["median"], win_at=wd["at"],
                        d_median=float(np.median([d["d"] for d in det])) if det else None,
                        contrast_median=float(np.median(con)) if con else None)
    return out


def hair_mask(img, grow=2):
    """Blonde hair (and its shadow tones) where it overlaps the skin areas: G/R above any skin tone
    (pale skin <= 0.85, its highlight ovals ~0.875, hair >= 0.89). The erase never touches it."""
    a = img[..., :3].astype(np.float32)
    m = (a[..., 1] / (a[..., 0] + 1e-3) > 0.885).astype(np.uint8)
    return cv2.dilate(m, disk(grow)).astype(bool) if grow else m.astype(bool)


def erase_view(view, clothed, bare, seed=0):
    """Remove the old body freckles inside the view's erase polygons from both images.
    Skin that was identical in both images stays identical."""
    H, W = bare.shape[:2]
    er = np.zeros((H, W), bool)
    for poly in view.get("erase", []):
        er |= poly_mask((H, W), poly)
    for poly in view.get("erase_protect", []):
        er &= ~poly_mask((H, W), poly)
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    sb = fill_small_holes(skin_mask(bare), 60, bare) & ~hair_mask(bare)
    sc = fill_small_holes(skin_mask(clothed), 60, clothed) & ~hair_mask(clothed)
    bare_c, rem_b = erase_dots(bare, er & sb, seed=seed)
    clo_c, rem_c = erase_dots(clothed, er & sc, seed=seed + 1)
    # only where the bare erase actually changed a pixel of identical skin (never touch other pixels)
    chg_b = np.abs(bare_c.astype(int) - bare[..., :3].astype(int)).max(-1) > 0
    clo_c = np.where((same & chg_b)[..., None], bare_c, clo_c)
    return clo_c, bare_c, rem_c | (rem_b & same), rem_b


def apply_view(view, clothed, bare, erase=True, maps_dir=None, dots=None):
    """Full pipeline for one view: erase old body freckles, build (or load) each area's density map,
    sample its dots, render the same field onto clothed and bare, and compute stats.
    Returns dict(clothed, bare, clean_clothed, clean_bare, dots{area}, dens{area}, stats, summary)."""
    shape = bare.shape[:2]
    if erase:
        cc, cb, rem_c, rem_b = erase_view(view, clothed, bare)
    else:
        cc, cb = clothed[..., :3].copy(), bare[..., :3].copy()
        rem_c = rem_b = np.zeros(shape, bool)
    masks = view_masks(cc, cb, view, view.get("exclude_visible"))
    dens, dts = {}, {}
    for name, a in view["areas"].items():
        mp = os.path.join(maps_dir, f"{view['name']}_{name}.npy") if maps_dir else None
        dens[name] = np.load(mp) if (mp and os.path.exists(mp)) else area_density(a, shape)
        dts[name] = dots[name] if (dots and name in dots) else sample_dots(dens[name], int(a["seed"]))
    allD = np.concatenate([dts[n] for n in view["areas"]], 0) if dts else np.zeros((0, len(DOT_FIELDS)))
    res = apply_pair(cc, cb, allD, masks=masks)
    st = view_stats(view, dts, dens, shape, rendered=dict(clothed=(cc, res["clothed"], masks["vis_clothed"]),
                                                            bare=(cb, res["bare"], masks["vis_bare"])))
    # which dots survived in each image (indices into allD); line checks on the dots actually drawn
    off = 0
    regs, lns = view_regions(view, shape), view_lines(view)
    tan = masks["tan"]
    for name in view["areas"]:
        n = len(dts[name])
        kb = res["kept_bare"]
        kc = res["kept_clothed"]
        st[name]["drawn_bare"] = int(((kb >= off) & (kb < off + n)).sum())
        st[name]["drawn_clothed"] = int(((kc >= off) & (kc < off + n)).sum())
        loc = (kb[(kb >= off) & (kb < off + n)] - off).astype(int)
        rg = {k.split(":", 1)[1] if ":" in k else "support": m for k, m in regs.items() if k.split(":")[0] == name}
        ln = {k.split(":", 1)[1]: v for k, v in lns.items() if k.split(":")[0] == name}
        sd = stats(dts[name], rg, ln, kept=loc)
        st[name]["drawn_bare_lines"] = {k: dict(within3=v["within3"], within6=v["within6"],
                                                hugging_ratio=v["hugging_ratio"]) for k, v in sd["lines"].items()}
        if len(loc):
            D = dts[name][loc]
            ti = tan[np.clip(D[:, 1].astype(int), 0, shape[0] - 1), np.clip(D[:, 0].astype(int), 0, shape[1] - 1)]
            st[name]["drawn_bare_on_tan"] = int((ti > 0.5).sum())
        else:
            st[name]["drawn_bare_on_tan"] = 0
        off += n
    summary = {n: dict(dots=st[n]["count"], drawn_bare=st[n]["drawn_bare"], drawn_clothed=st[n]["drawn_clothed"],
                       visible_1x=st[n].get("visible_1x")) for n in view["areas"]}
    return dict(clothed=res["clothed"], bare=res["bare"], clean_clothed=cc, clean_bare=cb, dots=dts, dens=dens,
                stats=st, summary=summary, masks=masks, removed_clothed=rem_c, removed_bare=rem_b,
                alpha_clothed=res["alpha_clothed"], alpha_bare=res["alpha_bare"])



# acceptance thresholds (README "Acceptance checks"); visible numbers are the 1x detector's
ACCEPT = dict(
    butt_crescent_mean=(24.0, 45.0),      # clothed crescent, visible dots / 50x50 (comic 25-37)
    butt_crescent_winmax=60.0,            # densest 50x50 window in the clothed crescent
    butt_upper_mean=(2.0, 9.0),           # bare, top of the buttock (target sprinkle 3-8)
    dot_d_median=(1.8, 2.8),              # visible half-max diameter px (comic 1.95-2.26)
    contrast_median=(18.0, 50.0),         # visible peak luminance drop on pale skin (comic 27-32)
    clark_evans=(0.6, 1.2),               # dot list, whole area: clumped .. random, never even/grid
    touching_share=(0.08, 0.50),          # dense crescent: many touching / in small clumps
    hugging_max=1.8,                      # drawn dots within 6 px of a hem/tan/outline/sleeve line
    stencil_max=0.85,                     # density iso-lines vs hem/tan/sleeve line (1 = parallel)
    butt_on_tan_min=5,                    # the field carries onto the tan below the crescent
    shoulder_mean_max=12.0,               # light dusting (bare, visible / 50x50)
    shoulder_winmax=25.0,
    shoulder_drawn_min=6,
    shoulder_on_tan_min=1,                # carries across the sleeve tan line
)


def acceptance(view, res, clothed_in=None, bare_in=None):
    """Pass/fail list for one apply_view() result. Each item: dict(area, check, value, limit, ok).
    With the input images, also checks that nothing changed outside the erase polygons and the
    freckle supports (the face and every other part of the art stay byte-identical)."""
    A = ACCEPT
    out = []

    def add(area, check, value, limit, ok):
        out.append(dict(area=area, check=check, value=None if value is None else round(float(value), 3),
                        limit=limit, ok=bool(ok)))

    def rng(area, check, v, lim):
        add(area, check, v, list(lim), v is not None and lim[0] <= v <= lim[1])

    st = res["stats"]
    for name, a in view["areas"].items():
        s1 = st[name]
        vis = s1.get("visible_1x", {})
        kind = a.get("kind", "butt")
        lines_d = s1.get("drawn_bare_lines", {})
        for ln, v in lines_d.items():
            if ln in ("cleft", "fold"):
                continue
            h = v["hugging_ratio"]
            if h is not None and v["within6"] >= 5:      # fewer dots than that are no evidence of a row
                add(name, "hugging_ratio_drawn:" + ln, h, A["hugging_max"], h <= A["hugging_max"])
        for ln, v in s1.get("lines", {}).items():
            if ln in ("hem", "tan_line", "sleeve_line") and v.get("stencil_field") is not None:
                add(name, "stencil_field:" + ln, v["stencil_field"], A["stencil_max"],
                    v["stencil_field"] <= A["stencil_max"])
            if ln == "fold":
                add(name, "dots_within_3px_of_fold", v["within3"], 0, v["within3"] == 0)
        ce = s1["regions"].get("support", {}).get("clark_evans")
        if s1["regions"].get("support", {}).get("count", 0) >= 40:   # too noisy for a light dusting
            rng(name, "clark_evans_support", ce, A["clark_evans"])
        if kind == "butt":
            c = vis.get("clothed", {}).get("crescent")
            if c:
                rng(name, "visible_crescent_clothed_mean_per50", c["mean_per50"], A["butt_crescent_mean"])
                if c["win_max"]:
                    add(name, "visible_crescent_clothed_win_max", c["win_max"], A["butt_crescent_winmax"],
                        c["win_max"] <= A["butt_crescent_winmax"])
            cb = vis.get("bare", {}).get("crescent")
            if cb:
                rng(name, "visible_crescent_bare_d_median", cb["d_median"], A["dot_d_median"])
                rng(name, "visible_crescent_bare_contrast_median", cb["contrast_median"], A["contrast_median"])
            u = vis.get("bare", {}).get("upper")
            if u:
                rng(name, "visible_upper_bare_mean_per50", u["mean_per50"], A["butt_upper_mean"])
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
            add(name, "drawn_bare_on_tan", s1.get("drawn_bare_on_tan"), A["shoulder_on_tan_min"],
                s1.get("drawn_bare_on_tan", 0) >= A["shoulder_on_tan_min"])
    if clothed_in is not None and bare_in is not None:
        H, W = bare_in.shape[:2]
        allowed = np.zeros((H, W), bool)
        for poly in view.get("erase", []):
            allowed |= poly_mask((H, W), poly)
        for a in view["areas"].values():
            allowed |= area_masks(a, (H, W))[0]
        for nm, before, after in (("clothed", clothed_in, res["clothed"]), ("bare", bare_in, res["bare"])):
            ch = np.abs(before[..., :3].astype(int) - after[..., :3].astype(int)).max(-1) > 0
            add("view", "changed_px_outside_areas_" + nm, int((ch & ~allowed).sum()), 0, not (ch & ~allowed).any())
    return out


def apply_pair(clothed, bare, dots, masks=None, view=None, clear_px=None, tan_strength=None):
    """Render ONE dot field onto a clothed and a bare image. Where skin shows in both images (and the
    pixels were identical before), the outputs are identical; the clothing simply hides the rest.
    Returns dict(clothed=..., bare=..., kept_clothed=..., kept_bare=..., alpha_*)."""
    if masks is None:
        masks = view_masks(clothed, bare, view, view.get("exclude_visible") if view else None)
    same = (np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2)
    ob, ab, kb = render(bare, dots, masks["vis_bare"], masks["tan"], clear_px, tan_strength, return_layers=True)
    oc, ac, kc = render(clothed, dots, masks["vis_clothed"], masks["tan"], clear_px, tan_strength, return_layers=True)
    # identical where both show the same skin and the same dot survived in both renders
    sync = same & masks["vis_clothed"] & masks["vis_bare"] & (np.abs(ac - ab) < 1e-6) & (ab > 0)
    oc = np.where(sync[..., None], ob, oc)
    return dict(clothed=oc, bare=ob, kept_clothed=kc, kept_bare=kb, alpha_clothed=ac, alpha_bare=ab)


# ----------------------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------------------
def _cli(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Taylor freckles v14 (spec 8).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("apply", help="erase old body freckles and apply a view's field to clothed+bare")
    a.add_argument("--view", required=True, help="front|herleft|herright|back or path to a view json")
    a.add_argument("--clothed", required=True)
    a.add_argument("--bare", required=True)
    a.add_argument("--out-clothed", required=True)
    a.add_argument("--out-bare", required=True)
    a.add_argument("--no-erase", action="store_true")
    a.add_argument("--maps", default=None, help="use saved density maps (maps/<view>_<area>.npy) instead of rebuilding")
    a.add_argument("--stats", default=None, help="write stats json here")
    a.add_argument("--dots", default=None, help="write the dot list json here")
    m = sub.add_parser("maps", help="rebuild density maps for a view from its json")
    m.add_argument("--view", required=True)
    m.add_argument("--shape", default=None, help="H,W (default from the view json)")
    m.add_argument("--out", default=os.path.join(HERE, "maps"))
    s = sub.add_parser("stats", help="stats of a dot json against a view's regions")
    s.add_argument("--view", required=True)
    s.add_argument("--dots", required=True)
    e = sub.add_parser("erase", help="erase dots inside a polygon")
    e.add_argument("--img", required=True)
    e.add_argument("--poly", required=True, help="json list of [x,y]")
    e.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "maps":
        view = load_view(args.view)
        H, W = (int(v) for v in (args.shape.split(",") if args.shape else view["shape"]))
        os.makedirs(args.out, exist_ok=True)
        for name, area in view["areas"].items():
            dens = area_density(area, (H, W))
            save_density(dens, os.path.join(args.out, f"{view['name']}_{name}.png"))
            print(name, "expected dots %.1f" % (dens.sum() / WIN_AREA), "peak %.1f" % dens.max())
        return 0
    if args.cmd == "erase":
        img = load_rgb(args.img)
        poly = json.loads(args.poly)
        clean, rem = erase_dots(img, poly_mask(img.shape, poly))
        save_rgb(clean, args.out)
        print("removed px", int(rem.sum()))
        return 0
    if args.cmd == "stats":
        view = load_view(args.view)
        with open(args.dots) as f:
            j = json.load(f)
        if isinstance(j, list):                       # a bare list: treat as the view's only area
            j = {next(iter(view["areas"])): j}
        dots = {k: dots_from_json(v) for k, v in j.items()}
        dens = {k: area_density(view["areas"][k], tuple(view["shape"])) for k in dots}
        print(json.dumps(view_stats(view, dots, dens), indent=1))
        return 0
    if args.cmd == "apply":
        view = load_view(args.view)
        cin, bin_ = load_rgb(args.clothed), load_rgb(args.bare)
        res = apply_view(view, cin, bin_, erase=not args.no_erase, maps_dir=args.maps)
        res["stats"]["acceptance"] = acceptance(view, res, cin, bin_)
        bad = [c for c in res["stats"]["acceptance"] if not c["ok"]]
        print("acceptance: %d checks, %d failed" % (len(res["stats"]["acceptance"]), len(bad)))
        for c in bad:
            print("  FAIL", c)
        save_rgb(res["clothed"], args.out_clothed)
        save_rgb(res["bare"], args.out_bare)
        if args.stats:
            with open(args.stats, "w") as f:
                json.dump(res["stats"], f, indent=1)
        if args.dots:
            with open(args.dots, "w") as f:
                json.dump({k: dots_to_json(v) for k, v in res["dots"].items()}, f)
        print(json.dumps(res["summary"], indent=1))
        return 0


if __name__ == "__main__":
    sys.exit(_cli())
