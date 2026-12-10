#!/usr/bin/env python3
"""freckles15: the shared, calibrated freckle tool for Taylor's turnaround, v15 (DECISIONS L1, L2, L5, L6;
research/RULES_J.md J4.1-J4.4).

What v15 draws (one field per view, the same layer in the clothed and the bare image):
    * the BUTT PATCH: real freckles on the TANNED lower buttock below the shorts' pale strip, densest at the
      v14b-calibrated comic crescent density, carrying down the backs of the thighs as one patch that fades
      to the scatter level by about mid-thigh; it thins toward the crisp shorts tan line (J4.3 g(d), W 12 px);
      under the denim only one or two faint spots (and at most one mole) per buttock;
    * a LIGHT BODY SCATTER where the sun hits (J4.3 zone map, L6: the densest scatter zone = 1/3 of the butt
      peak): forearms, upper arms below the sleeve, thighs, knees, shins, tops of the feet, lower back, flanks,
      midriff, the bare lower breast, and very light under the tee (shoulders, chest, upper back);
    * soft T-shirt edges (the field ramps down to the under-tee value) and crisp shorts edges.

Everything is read from the two images: skin, ink, hair, the background, the tan level of every pixel (a
shading-invariant fit, so a repainted MED tee zone or PALE_R works), the garment that covers each untanned
area (white tee / denim / other, from the clothed image), the tan lines, hems and silhouettes. The view json
(maps/<view>.json, written by make_views15.py) only gives the body parts (polygons + elbow/knee levels, for
the zone map and the surface direction), no-dot zones (head, hair, band-aid, areolae, navel, tuft) and a
few butt landmarks (fold search zone, cleft, crotch ends, patch zone, cheeks for the covered-skin spots).

Only numpy, scipy, PIL and cv2. Deterministic. See README.md and calibration.md.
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
TOOL_VERSION = "15"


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
DOT_FIELDS = ["x", "y", "d", "aspect", "angle", "tone", "hue", "lobes", "lobe_seed", "kind"]
KIND_FRECKLE, KIND_SPOT, KIND_MOLE = 0, 1, 2     # v15: faint covered-skin spots and moles (J4.1, J4.3)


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
    """Exact: float32 values are written with repr (round-trips bit for bit), lobe seeds as ints. The lobe
    seed is stored as a float32 in the array (as in v14b), so the int written here is that float's value."""
    out = []
    for row in as_dots(dots):
        d = {k: float(v) for k, v in zip(DOT_FIELDS, row)}
        d["lobes"], d["lobe_seed"], d["kind"] = int(row[7]), int(row[8]), int(row[9])
        out.append(d)
    return out


def dots_from_json(lst):
    """Reads v15 (10 fields) and v14b (9 fields, kind = freckle) dot lists."""
    return np.array([[d.get(k, 0) for k in DOT_FIELDS] for d in lst], np.float32).reshape(-1, len(DOT_FIELDS))


def as_dots(D):
    """N x 10 float32 dot array (a v14b N x 9 array gets kind = 0)."""
    D = np.asarray(D, np.float32)
    if D.size == 0:
        return np.zeros((0, len(DOT_FIELDS)), np.float32)
    D = D.reshape(-1, D.shape[-1])
    if D.shape[1] == 9:
        D = np.concatenate([D, np.zeros((len(D), 1), np.float32)], 1)
    return D


# ----------------------------------------------------------------------------------------------
# render
# ----------------------------------------------------------------------------------------------
def _dot_stamp(row, ss=8):
    """Coverage stamp of one dot (float32 HxW at 1x) and its top-left integer offset."""
    x, y, d, asp, ang, tone, hue, lobes, lseed = [float(v) for v in row[:9]]
    kind = int(row[9]) if len(row) > 9 else KIND_FRECKLE
    if kind != KIND_FRECKLE:
        return _spot_stamp(x, y, d, asp, ang, kind)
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


def _spot_stamp(x, y, d, asp, ang, kind, ss=8):
    """Covered-skin spot (kind 1: soft, warm, faint, 3-4 px, Gaussian-ish profile) or mole (kind 2: round,
    uniform, crisp edge, 3-5 px). Same return convention as _dot_stamp."""
    r = d / 2.0
    R = int(math.ceil(r * 1.6 + 3))
    x0, y0 = int(math.floor(x)) - R, int(math.floor(y)) - R
    n = 2 * R + 1
    gy, gx = np.mgrid[0:n * ss, 0:n * ss].astype(np.float32)
    gx = (gx + 0.5) / ss + x0 - x
    gy = (gy + 0.5) / ss + y0 - y
    c, s_ = math.cos(ang), math.sin(ang)
    u = (gx * c + gy * s_) / math.sqrt(asp)
    v = (-gx * s_ + gy * c) * math.sqrt(asp)
    q = np.sqrt(u * u + v * v) / max(r, 0.5)
    if kind == KIND_MOLE:
        m = (q <= 1.0).astype(np.float32)
        m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA)
        m = cv2.GaussianBlur(m, (0, 0), 0.35)
    else:
        m = np.exp(-0.5 * (q * 1.25) ** 2 * 2.0).astype(np.float32)      # soft: half-max at ~d
        m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA)
    return m.astype(np.float32), x0, y0


def spot_colour_mult(kind, tone):
    """Multiplier at full coverage: a faint warm spot (tone = luminance contrast 0.10-0.15) or a mole."""
    if int(kind) == KIND_MOLE:
        return np.array([0.62, 0.56, 0.54], np.float32)
    c = float(tone)
    return np.clip(np.array([1 - c * 0.92, 1 - c * 1.06, 1 - c * 1.12], np.float32), 0.5, 1.0)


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
        kind = int(row[9]) if len(row) > 9 else KIND_FRECKLE
        mult = dot_colour_mult(row[5], row[6]) if kind == KIND_FRECKLE else spot_colour_mult(kind, row[5])
        # the stamp's faint tail never reaches past the visible skin (zero zones stay exactly 0)
        a = sub * st * opacity * visible_mask[ya:yb, xa:xb]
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
    """Nearest-neighbour distance and index (KD-tree: fields of many thousand dots)."""
    xy = np.asarray(xy, np.float64).reshape(-1, 2)
    if len(xy) < 2:
        return np.full(len(xy), np.nan), np.full(len(xy), -1)
    from scipy.spatial import cKDTree
    d, j = cKDTree(xy).query(xy, k=2)
    return d[:, 1], j[:, 1]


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
    D = as_dots(dots)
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




# ==============================================================================================
# v15: real-skin freckles (DECISIONS L1, L2, L5, L6; RULES_J J4.1-J4.4)
# ==============================================================================================
# Density unit everywhere: expected (map) dots per 50x50 px, before garments hide any (RULES_J J0).
V15 = dict(
    # L6: the butt patch at the v14b-calibrated comic crescent density: map 78-85 (target 81) over its core
    # (patch >= 85 % of its plateau). `butt_peak` is the plateau; the core's mean comes out ~10-17 % lower
    # (the 85-100 % shoulder of the core, the cleft and fold factors, the outline cap).
    patch_target=81.0,
    butt_peak=92.0,
    # L6: the densest scatter zone (factor 1.6) = 1/3 of the butt patch -> L = 81 / 3 / 1.6 = 16.9
    L=81.0 / 3.0 / 1.6,
    max_map=100.0,                      # J4.3 cap
    # J4.3 freckle ramp widths W (px): crisp shorts lines (L6: W 7-14), soft T-shirt lines (L5 Q5 = soft)
    W_denim=12.0, W_sleeve=25.0, W_neck=25.0, W_crop=80.0,
    # patchiness (J4.1: +-30 % at about 40-60 px) and a weaker small-scale term
    noise_amp=0.30, noise_scale=50.0, noise_amp2=0.10, noise_scale2=20.0,
    blend_sigma=14.0,                   # zone factors blend over ~2 sigma: no part boundary is a density edge
    outline_cap_px=25.0,                # J4.1: within 25 px of a silhouette, cap at the face-on value inside
    flatten_aspect=1.5,                 # ... and flatten the dots there (aspect up to ~2, long axis along it)
    fold_zero_px=3.0, fold_half_px=10.0,          # J4.3: 0 within 3 px of the gluteal fold, x0.5 within 10 px
    cleft_min=0.35, cleft_start_px=30.0, cleft_full_px=110.0,   # inner third toward the cleft: 0.35 (J4.3)
    crotch_zero_px=20.0, crotch_fade_px=16.0,     # last 20 px at the crotch end: 0
    patch_fade_t=(0.0, 0.55),           # patch: 1 above the fold, 0 at t = 0.55 (t: 0 fold .. 1 knee): mid-thigh
    # patch weight by the surface direction: 1 within 30 deg of straight back, 0.30 at the outer side (comic
    # side-back panel: 22-28 map), 0.35 at the inner side (lighter toward the inner thigh), 0 at the front
    patch_phi_full=30.0, patch_lat=0.30, patch_med=0.35, patch_lat_zero=135.0, patch_med_zero=125.0,
    hair_fade_px=35.0, hair_fade_min=0.5,         # J4.3: lower back under the hair tips 1.4 -> 0.7
    sparse_map=15.0,                    # J4.1: below this, loose clusters of 3-6 dots (8-15 px across)
    spot_clear_px=15.0,                 # covered-skin spots: not within 15 px of a cleft, hem, tan line, ink
    tan_thr_first=0.6,                  # first-pass tan threshold on the tan level e (PALE ~0, MED ~0.4, TAN ~1)
    covered_reach_px=45.0,              # an untanned area belongs to the garment it touches (pale strips)
    areola_max_px=2500,                 # a small tanned island enclosed by covered skin (areola) gets no dots
)
# Zone factors (x L) per body segment and surface direction (anterior, posterior, lateral, medial): J4.3
# zone map with L6's order (forearms ~ fronts of the thighs > upper arms below the sleeve > shins > lower back
# > flanks > midriff; under the tee 0.05-0.4). Hands 0 (DECISIONS/brief list; set 1.4 for J4.3's option).
FACTORS_TAN = dict(
    hand=dict(A=0.0, P=0.0, Lat=0.0, Med=0.0),
    forearm=dict(A=1.0, P=1.6, Lat=1.6, Med=0.5),
    upperarm=dict(A=0.6, P=1.4, Lat=1.4, Med=0.5),
    shoulder=dict(A=0.6, P=1.4, Lat=1.4, Med=0.5),
    torso_neck=dict(A=0.9, P=0.3, Lat=0.9, Med=0.9),       # V of the chest / sides of the neck / nape
    torso_breast=dict(A=0.4, P=1.25, Lat=0.7, Med=0.7),    # bare lower breast below the crop hem
    torso_mid=dict(A=0.7, P=1.25, Lat=1.0, Med=1.0),       # midriff, lower back, flanks
    torso_pelvis=dict(A=0.7, P=1.25, Lat=1.2, Med=1.2),    # (mostly denim; the outer hip below the cuff)
    thigh=dict(A=1.6, P=1.0, Lat=1.2, Med=0.5),
    knee=dict(A=1.3, P=0.35, Lat=1.1, Med=0.9),
    shank=dict(A=1.3, P=0.9, Lat=1.1, Med=0.9),
    foot=dict(A=1.3, P=0.4, Lat=1.0, Med=1.0),
)
FACTORS_TEE = dict(
    hand=dict(A=0.0, P=0.0, Lat=0.0, Med=0.0),
    forearm=dict(A=0.4, P=0.4, Lat=0.4, Med=0.2),
    upperarm=dict(A=0.3, P=0.4, Lat=0.4, Med=0.15),        # upper arm above the sleeve line
    shoulder=dict(A=0.4, P=0.4, Lat=0.4, Med=0.2),         # shoulder tops
    torso_neck=dict(A=0.15, P=0.25, Lat=0.15, Med=0.15),
    torso_breast=dict(A=0.15, P=0.25, Lat=0.05, Med=0.05),  # chest and breasts 0.15, sides/armpits 0.05
    torso_mid=dict(A=0.15, P=0.25, Lat=0.05, Med=0.05),
    torso_pelvis=dict(A=0.15, P=0.25, Lat=0.05, Med=0.05),
    thigh=dict(A=0.0, P=0.0, Lat=0.0, Med=0.0), knee=dict(A=0.0, P=0.0, Lat=0.0, Med=0.0),
    shank=dict(A=0.0, P=0.0, Lat=0.0, Med=0.0), foot=dict(A=0.0, P=0.0, Lat=0.0, Med=0.0),
)
# sampling styles: the butt patch keeps the v14b-calibrated crescent stipple; the scatter is loose clusters
PATCH_SAMPLE = dict(loose_lo=0.35, loose_hi=0.80, ref=110.0, k_mean=3.2, sigma=(1.8, 4.2),
                    tone_mix=[0.22, 0.40, 0.38])
SCATTER_SAMPLE = dict(loose_lo=0.12, loose_hi=0.62, d_lo=10.0, d_hi=40.0, k_range=(3, 6), sigma=(2.2, 3.8),
                      tone_mix=[0.14, 0.46, 0.40])
SPOT_PARAMS = dict(per_cheek=(1, 2), mole_p=0.5, spot_d=(3.0, 4.0), spot_contrast=(0.10, 0.15),
                   mole_d=(3.0, 5.0), groin=(0, 1), groin_mole_p=0.5)
# zones (masks["zone"])
Z_NONE, Z_TAN, Z_TEE, Z_DENIM, Z_OTHER = 0, 1, 2, 3, 4
ZONE_NAMES = {Z_NONE: "none", Z_TAN: "tan", Z_TEE: "tee", Z_DENIM: "denim", Z_OTHER: "other"}
# tan-level anchors measured on the v14 art (medians of the lit / shaded tan and pale clusters, all views)
TAN_ANCHORS = dict(tan_lit=(226, 160, 135), tan_sh=(180, 111, 87), pale_lit=(241, 209, 178),
                   pale_sh=(185, 150, 119))


def g_ramp(d, W):
    """J4.3 freckle ramp: d = signed px from the tan edge's 50 % point into the tanned side, W = ramp width.
    0.10 at the line, 0.5 at W/2, 0.9 at W; ~0.01 at W/2 into the covered side."""
    W = np.maximum(np.asarray(W, np.float32), 1.0)
    return (1.0 / (1.0 + np.exp(-(np.asarray(d, np.float32) - W / 2.0) / (W / 4.4)))).astype(np.float32)


# ----------------------------------------------------------------------------------------------
# reading the images
# ----------------------------------------------------------------------------------------------
def hair_mask(img, grow=2):
    """Blonde hair (and its lit tones) where it overlaps the skin: G/R above any skin tone (pale skin
    <= 0.85, its highlight ovals ~0.875, hair >= 0.89). Shadowed hair can fall below this: the views
    cover the hair masses with `nodot.hair` polygons."""
    a = img[..., :3].astype(np.float32)
    m = (a[..., 1] / (a[..., 0] + 1e-3) > 0.885).astype(np.uint8)
    return cv2.dilate(m, disk(grow)).astype(bool) if grow else m.astype(bool)


def background_mask(img, tol=7, lo=176, hi=226, min_area=300):
    """The flat neutral-grey background (and the closed gaps between limbs): neutral-grey components that
    touch the image border or are larger than min_area px."""
    a = img[..., :3].astype(np.int16)
    L = lum(img)
    neu = ((np.abs(a[..., 0] - a[..., 1]) <= tol) & (np.abs(a[..., 1] - a[..., 2]) <= tol) & (L >= lo) & (L <= hi))
    n, lab, st, _ = cv2.connectedComponentsWithStats(neu.astype(np.uint8), 4)
    H, W = L.shape
    keep = np.zeros(n, bool)
    touch = (st[:, 0] == 0) | (st[:, 1] == 0) | (st[:, 0] + st[:, 2] >= W) | (st[:, 1] + st[:, 3] >= H)
    keep[1:] = touch[1:] | (st[1:, 4] >= min_area)
    return keep[lab]


def tan_level(img, mask, anchors=None):
    """Shading-invariant tan level e per pixel (0 = untanned pale, 1 = full tan; MED ~0.4) and shading t
    (0 = lit, 1 = shade), from a least-squares fit of each colour to P(t)^(1-e) * T(t)^e per channel, with
    P, T interpolated in log space between the lit and shaded anchors. Works on repainted skin (MED,
    PALE_R) because it measures the colour, not the art's current classes. Returns (e, t, residual)."""
    A = TAN_ANCHORS if anchors is None else anchors
    a = img[..., :3].astype(np.int64)
    key = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    E = np.zeros(mask.shape, np.float32)
    T = np.zeros(mask.shape, np.float32)
    R = np.zeros(mask.shape, np.float32)
    if not mask.any():
        return E, T, R
    u, inv = np.unique(key[mask], return_inverse=True)
    rgb = np.stack([(u >> 16) & 255, (u >> 8) & 255, u & 255], 1).astype(np.float64)
    y = np.log(np.maximum(rgb, 1))
    p0, ps = np.log(A["pale_lit"]), np.log(A["pale_sh"])
    q0, qs = np.log(A["tan_lit"]), np.log(A["tan_sh"])
    best = np.full(len(u), np.inf)
    be = np.zeros(len(u))
    bt = np.zeros(len(u))
    for t in np.arange(-1.2, 2.21, 0.04):
        Av = p0 + t * (ps - p0)
        Bv = (q0 - p0) + t * ((qs - q0) - (ps - p0))
        e = ((y - Av) @ Bv) / (Bv @ Bv)
        r = y - Av[None] - e[:, None] * Bv[None]
        err = (r * r).sum(1)
        better = err < best
        best[better] = err[better]
        be[better] = e[better]
        bt[better] = t
    E[mask] = be[inv]
    T[mask] = bt[inv]
    R[mask] = np.sqrt(best[inv])
    return E, T, R


def garment_classes(clothed, occ, y_tee_split, y_feet_split):
    """For skin of the bare image that the clothed image hides (`occ`): which garment hides it.
    1 = the T-shirt (white or its red trim, above y_tee_split), 2 = denim (blue; white pocket linings
    below y_tee_split), 3 = anything else (flip-flops, visor: everything below y_feet_split).
    Ink and shadow pixels take the class of the nearest classified pixel."""
    from scipy import ndimage as ndi
    a = clothed[..., :3].astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = lum(a)
    mx, mn = a.max(-1), a.min(-1)
    H, W = L.shape
    yy = np.mgrid[0:H, 0:W][0]
    blue = (B > R + 8) & (L < 200)
    white = (mx - mn < 34) & (L >= 150) & ~blue
    red = (R > G + 50) & (R > B + 40)
    cls = np.zeros((H, W), np.uint8)
    cls[occ & blue] = 2
    cls[occ & white & (yy < y_tee_split)] = 1
    cls[occ & white & (yy >= y_tee_split)] = 2
    cls[occ & red & (yy < y_tee_split)] = 1
    # red below the split = the gloves: they only hide tanned hands, so they do not name a garment;
    # untanned skin behind a glove belongs to the garment around it (denim)
    unk = occ & (cls == 0)
    if (cls > 0).any() and unk.any():
        _, (iy, ix) = ndi.distance_transform_edt(cls == 0, return_indices=True)
        cls[unk] = cls[iy[unk], ix[unk]]
    cls[occ & (yy >= y_feet_split)] = 3
    return cls


def polys_mask(shape, polys):
    m = np.zeros(shape[:2], bool)
    for p in polys or []:
        m |= poly_mask(shape, p)
    return m


def _signed_dist(inside, region=None):
    """Signed distance (px) to the boundary of `inside`: + inside, - outside, measured from the 50 % point
    between pixel centres (+-0.5). `region` restricts which pixels count (others are ignored as sources)."""
    if region is not None:
        ins = inside & region
        out = ~inside & region
    else:
        ins, out = inside, ~inside
    d_in = edt(out) - 0.5            # distance of an inside pixel to the nearest outside pixel
    d_out = edt(ins) - 0.5
    return np.where(inside, d_in, -d_out).astype(np.float32)


def _nontan_in_polys(polys, skin, Es, thr, keep_tan_px=1500):
    """Untanned pixels inside `polys` (hair beside a tanned limb, a band-aid): every pixel of the polygon
    except tanned skin that is connected to tanned skin outside it or is a large piece of its own;
    small tanned specks inside (shaded hair that happens to read as tan) count as untanned too."""
    pm = polys_mask(skin.shape, polys)
    if not pm.any():
        return pm
    tan = skin & (Es >= thr)
    n, lab, st, _ = cv2.connectedComponentsWithStats((tan & pm).astype(np.uint8), 8)
    if n <= 1:
        return pm & skin
    border = pm & ~cv2.erode(pm.astype(np.uint8), disk(2)).astype(bool)
    outside_tan = cv2.dilate((tan & ~pm).astype(np.uint8), disk(2)).astype(bool)
    keep = np.zeros(n, bool)
    keep[np.unique(lab[(lab > 0) & (border | outside_tan)])] = True
    keep |= st[:, 4] >= keep_tan_px
    keep[0] = False
    kept = keep[lab]
    out = pm & skin & ~kept
    return cv2.dilate(out.astype(np.uint8), disk(2)).astype(bool) & pm


def view_masks15(clothed, bare, view):
    """Everything the v15 field needs from the two images (no hand-drawn lines):
      fg / bg, silhouette distance, skin (bare, clothed), visible skin per image, hair, ink lines,
      e (tan level), tanw (render strength 0 pale .. 1 tan), garment classes of the hidden skin, zone
      (TAN / TEE / DENIM / OTHER per bare skin pixel), tan steps, hems, the no-dot mask."""
    H, W = bare.shape[:2]
    LM = view.get("landmarks", {})
    bg = background_mask(bare)
    fg = ~bg
    nd = view.get("nodot", {})
    ndn = view.get("nodot_nontan", {})
    nodot = polys_mask((H, W), sum((list(v) for v in nd.values()), []))
    hair_poly = polys_mask((H, W), nd.get("hair", []))
    skin_b = fill_small_holes(skin_mask(bare), 60, bare)
    skin_c = fill_small_holes(skin_mask(clothed), 60, clothed)
    # tan level (on the bare image); a 5x5 median of e ignores anti-aliasing and grain
    E, Tsh, Rres = tan_level(bare, skin_b)
    Eu = np.clip(np.round((E + 1.0) * 100), 0, 255).astype(np.uint8)
    Es = (cv2.medianBlur(Eu, 5).astype(np.float32) / 100.0 - 1.0)
    Es = np.where(skin_b, Es, E)
    thr0 = V15["tan_thr_first"]
    nt_hair = _nontan_in_polys(ndn.get("hair", []), skin_b, Es, thr0)
    nt_other = _nontan_in_polys(sum((list(v) for k, v in ndn.items() if k != "hair"), []), skin_b, Es, thr0)
    hair_poly |= nt_hair
    nodot |= nt_hair | nt_other
    hair_b = hair_mask(bare, 1) | hair_poly
    # hair masses only (hair_mask also catches the thin blue-grey rim light along every outline): the
    # view's hair polygons plus thick hair-coloured pixels within 25 px of them
    seeds = hair_poly | polys_mask((H, W), nd.get("head", []))
    hm0 = cv2.morphologyEx((hair_mask(bare, 0) & fg).astype(np.uint8), cv2.MORPH_OPEN, disk(2)).astype(bool)
    near_seed = cv2.dilate(seeds.astype(np.uint8), disk(25)).astype(bool)
    hair_real = ((hm0 & near_seed) | hair_poly) & ~polys_mask((H, W), nd.get("head", []))
    lines_hard_b, lines_soft_b = line_mask(bare, return_parts=True)
    lines_b = lines_hard_b | lines_soft_b
    lines_c = line_mask(clothed) | lines_b
    body_b = skin_b & ~hair_b & ~nodot
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    same0 = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) == 0
    occ = body_b & ~skin_c & ~same
    occ = cv2.morphologyEx(occ.astype(np.uint8), cv2.MORPH_OPEN, disk(1)).astype(bool) | (occ & ~same)
    gcls = garment_classes(clothed, occ, LM.get("y_tee_split", 820), LM.get("y_feet_split", 10 ** 6))
    zone = _zones(Es, body_b, occ, gcls, view)
    # second pass: the 50 % point between the covered level and the tan level, per covering garment
    lv = {}
    for z in (Z_TAN, Z_TEE, Z_DENIM):
        m = (zone == z) & body_b
        lv[z] = float(np.median(Es[m])) if m.sum() > 200 else None
    e_tan = lv[Z_TAN] if lv[Z_TAN] is not None else 1.0
    thr = {}
    for z in (Z_TEE, Z_DENIM):
        e_cov = lv[z] if lv[z] is not None else 0.0
        thr[z] = 0.5 * (e_cov + e_tan)
    zone = _zones(Es, body_b, occ, gcls, view, thr=thr)
    zone = np.where(body_b, zone, Z_NONE).astype(np.uint8)
    e_den = lv[Z_DENIM] if lv[Z_DENIM] is not None else 0.0
    tanw = np.clip((Es - e_den) / max(e_tan - e_den, 0.3), 0, 1)
    tanw = np.where(skin_b, cv2.GaussianBlur(tanw.astype(np.float32), (0, 0), 0.8), 0).astype(np.float32)
    vis_b = skin_b & ~lines_b & ~hair_b & ~nodot
    vis_c = skin_c & ~lines_c & skin_b & ~hair_mask(clothed, 1) & ~hair_poly & ~nodot
    vis_c = np.where(same, vis_b, vis_c & vis_b)
    occ_c = vis_b & ~vis_c
    occ_c = cv2.morphologyEx(occ_c.astype(np.uint8), cv2.MORPH_OPEN, disk(1)).astype(bool) | (occ_c & ~same)
    hem = vis_c & (edt(occ_c) <= 1.5)
    tanm = zone == Z_TAN
    interior = cv2.erode((skin_b & ~hair_b).astype(np.uint8), disk(3)).astype(bool)
    covered = (zone == Z_TEE) | (zone == Z_DENIM)
    step = (tanm & cv2.dilate(covered.astype(np.uint8), disk(1)).astype(bool)) & interior
    step_den = step & cv2.dilate((zone == Z_DENIM).astype(np.uint8), disk(1)).astype(bool)
    step_tee = step & ~step_den
    sil = edt(bg).astype(np.float32)
    return dict(img_bare=bare[..., :3], bg=bg, fg=fg, sil_dist=sil, skin_b=skin_b, skin_c=skin_c, body_b=body_b, hair=hair_b,
                hair_real=hair_real,
                nodot=nodot, ink=lines_b, ink_hard=lines_hard_b, lines_clothed=lines_c, same=same, same0=same0,
                e=Es, e_raw=E, shade=Tsh, tanw=tanw, garment=gcls, occ=occ, zone=zone, levels=lv, thr=thr,
                vis_bare=vis_b, vis_clothed=vis_c, occ_clothed=occ_c, hem=hem, tan_step=step,
                tan_step_denim=step_den, tan_step_tee=step_tee, tan=tanw)


def _zones(Es, body, occ, gcls, view, thr=None):
    """TAN / TEE / DENIM / OTHER for every body pixel of the bare image.
    Untanned skin belongs to the garment that hides it in the clothed image; an untanned area visible in
    both images (the even pale strips beside the garments, 7-USER) belongs to the garment it touches.
    Untanned islands that touch no garment (a highlight) count as tan; tanned islands enclosed by covered
    skin (areolae) are OTHER (no dots)."""
    from scipy import ndimage as ndi
    P = V15
    if thr is None:
        nontan = body & (Es < P["tan_thr_first"])
    else:
        # the threshold of the nearest garment class (pale strips sit next to their garment)
        cls = np.where(occ, gcls, 0)
        if (cls > 0).any():
            _, (iy, ix) = ndi.distance_transform_edt(cls == 0, return_indices=True)
            near = cls[iy, ix]
        else:
            near = np.zeros(Es.shape, np.uint8)
        t_map = np.where(near == 1, thr[Z_TEE], thr[Z_DENIM]).astype(np.float32)
        nontan = body & (Es < t_map)
    nontan |= occ & ~(body & (Es >= (P["tan_thr_first"] if thr is None else 10)))  # hidden skin: by its tan
    nontan &= body
    if thr is not None:
        # hidden tanned skin stays tan (hands under the gloves, tan under a riding-up hem)
        nontan &= ~(occ & (Es >= t_map))
    else:
        nontan &= ~(occ & (Es >= P["tan_thr_first"]))
    cls = np.where(occ & nontan, gcls, 0).astype(np.uint8)
    zone = np.where(body, Z_TAN, Z_NONE).astype(np.uint8)
    if (cls > 0).any():
        dist, (iy, ix) = ndi.distance_transform_edt(cls == 0, return_indices=True)
    else:
        dist = np.full(Es.shape, 1e6, np.float32)
        iy = ix = np.zeros(Es.shape, int)
    n, lab = cv2.connectedComponents(nontan.astype(np.uint8), connectivity=8)
    touch = np.zeros(n, bool)
    if n > 1:
        near_occ = cv2.dilate((cls > 0).astype(np.uint8), disk(3)).astype(bool)
        touch[np.unique(lab[nontan & near_occ])] = True
        touch[0] = False
    tl = touch[lab] & nontan
    # below the feet split, no untanned skin is freckled (strap marks, soles, heel caps)
    yf = view.get("landmarks", {}).get("y_feet_split", 10 ** 6)
    feet_nt = nontan & (np.arange(Es.shape[0])[:, None] >= yf)
    reach = tl & (dist <= P["covered_reach_px"])
    zc = np.where(reach, cls[iy, ix], 0)
    zone[zc == 1] = Z_TEE
    zone[zc == 2] = Z_DENIM
    zone[zc == 3] = Z_OTHER
    zone[tl & ~reach] = Z_OTHER
    zone[feet_nt] = Z_OTHER
    # tanned islands enclosed by covered skin: areolae / nipples (J3-A: own colour, no freckles)
    tanm = zone == Z_TAN
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(tanm.astype(np.uint8), 8)
    cov = (zone == Z_TEE) | (zone == Z_DENIM)
    for i in range(1, n2):
        if st2[i, 4] > P["areola_max_px"]:
            continue
        x0, y0, w, h = st2[i, :4]
        sl = (slice(max(0, y0 - 4), y0 + h + 4), slice(max(0, x0 - 4), x0 + w + 4))
        comp = lab2[sl] == i
        ring = cv2.dilate(comp.astype(np.uint8), disk(3)).astype(bool) & ~comp & body[sl]
        if ring.sum() >= 8 and cov[sl][ring].mean() >= 0.7:
            zone[sl][comp] = Z_OTHER
    return zone


# ----------------------------------------------------------------------------------------------
# body parts and surface direction
# ----------------------------------------------------------------------------------------------
SEG_ORDER = ["hand", "forearm", "upperarm", "shoulder", "torso_neck", "torso_breast", "torso_mid",
             "torso_pelvis", "thigh", "knee", "shank", "foot"]


def _part_segments(part, H, W):
    """Segment index map (into SEG_ORDER) of one part from its y-levels."""
    yy = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
    lv = part.get("levels", {})
    seg = np.full((H, W), -1, np.int16)
    k = part["kind"]
    if k == "arm":
        bounds = [("shoulder", lv.get("y_shoulder", -1)), ("upperarm", lv["y_elbow"]),
                  ("forearm", lv["y_wrist"]), ("hand", 10 ** 6)]
    elif k == "leg":
        kn = lv["y_knee"]
        kh = lv.get("knee_half", 35)
        bounds = [("thigh", kn - kh), ("knee", kn + kh), ("shank", lv["y_ankle"]), ("foot", 10 ** 6)]
    elif k == "torso":
        bounds = [("torso_neck", lv["y_chest"]), ("torso_breast", lv["y_breast_bottom"]),
                  ("torso_mid", lv["y_waist"]), ("torso_pelvis", 10 ** 6)]
    else:
        raise ValueError(k)
    lo = -1e9
    for name, hi in bounds:
        seg[(yy >= lo) & (yy < hi)] = SEG_ORDER.index(name)
        lo = hi
    return seg


def _runs_u(mask):
    """Relative position across each horizontal run of `mask`: -1 at the run's left end, +1 at its right end."""
    H, W = mask.shape
    u = np.zeros((H, W), np.float32)
    width = np.zeros((H, W), np.float32)
    ys = np.nonzero(mask.any(1))[0]
    for y in ys:
        row = mask[y].astype(np.int8)
        d = np.diff(np.concatenate([[0], row, [0]]))
        starts = np.nonzero(d == 1)[0]
        ends = np.nonzero(d == -1)[0]
        for a, b in zip(starts, ends):
            n = b - a
            if n <= 1:
                continue
            xs = np.arange(a, b, dtype=np.float32)
            u[y, a:b] = (2 * (xs + 0.5 - a) / n - 1)
            width[y, a:b] = n
    return u, width


def _snap_region(pm, img, region, band):
    """Snap a rough polygon's border to the strongest colour edge within +-band px (watershed from the
    polygon shrunk by `band` and the outside grown by `band`): where an arm's outline is drawn by
    shading rather than ink, the part border still follows the drawing."""
    ys, xs = np.nonzero(cv2.dilate(pm.astype(np.uint8), disk(band + 2)))
    if len(ys) == 0:
        return pm
    y0, y1 = max(0, ys.min() - 2), min(pm.shape[0], ys.max() + 3)
    x0, x1 = max(0, xs.min() - 2), min(pm.shape[1], xs.max() + 3)
    sub = pm[y0:y1, x0:x1]
    reg = region[y0:y1, x0:x1]
    inner = cv2.erode(sub.astype(np.uint8), disk(band)).astype(bool)
    outer = ~cv2.dilate(sub.astype(np.uint8), disk(band)).astype(bool)
    mk = np.zeros(sub.shape, np.int32)
    mk[outer | ~reg] = 2
    mk[inner & reg] = 1
    im = np.ascontiguousarray(img[y0:y1, x0:x1, :3][..., ::-1]).astype(np.uint8)
    cv2.watershed(im, mk)
    out = pm.copy()
    res = mk == 1
    # watershed lines (-1) go to whichever side the rough polygon had
    out[y0:y1, x0:x1] = np.where(mk == -1, sub, res)
    return out


def part_labels(view, masks, shape):
    """Body-part label map (index into view['parts'] + 1). The skin is split into pieces by its own ink
    lines and by the view's `cuts` (short barrier polylines at the junctions with no ink: shoulder,
    hip); every piece goes whole to the last listed part whose rough polygon holds >= 60 % of it, pieces
    that no polygon holds that well are split pixel-wise by the polygons (later ones on top), and ink
    and leftover pixels take the label of the nearest labelled pixel. So the polygons only need to be
    rough: the art's own lines decide the borders."""
    from scipy import ndimage as ndi
    H, W = shape[:2]
    parts = view["parts"]
    body = masks["fg"] & ~masks["hair"]
    bar = np.zeros((H, W), np.uint8)
    for c in view.get("cuts", []):
        cv2.polylines(bar, [np.round(np.asarray(c, np.float32)).astype(np.int32)], False, 1, 3)
    ink = cv2.dilate(masks["ink"].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    pieces = body & ~ink & ~bar.astype(bool)
    n, lab = cv2.connectedComponents(pieces.astype(np.uint8), connectivity=4)
    pms = [poly_mask((H, W), p["poly"]) for p in parts]
    tot = np.bincount(lab[pieces], minlength=n).astype(np.float64)
    cnt = np.stack([np.bincount(lab[pieces & pm], minlength=n) for pm in pms], 0).astype(np.float64)
    frac = cnt / np.maximum(tot, 1)[None]
    owner = np.zeros(n, np.int16)
    for k in range(len(parts)):
        owner[frac[k] >= 0.6] = k + 1
    # a piece that a LATER part's polygon also covers substantially (an arm whose outline does not
    # close it off from the trunk) is not given away whole: it is split by the polygons
    for k in range(len(parts)):
        later = np.zeros(n, bool)
        for j in range(k + 1, len(parts)):
            later |= (frac[j] >= 0.12) & (cnt[j] >= 1500)
        owner[(owner == k + 1) & later] = 0
    owner[0] = 0
    label = np.where(pieces, owner[lab], 0).astype(np.int16)
    split = pieces & (label == 0)
    img = masks.get("img_bare")
    for k, pm in enumerate(pms):
        band = int(parts[k].get("snap_px", 0))
        if img is not None and band > 0 and (split & pm).any():
            pm = _snap_region(pm, img, split, band)
        label[split & pm] = k + 1
    known = label > 0
    if known.any():
        _, (iy, ix) = ndi.distance_transform_edt(~known, return_indices=True)
        fill = body & ~known
        label[fill] = label[iy[fill], ix[fill]]
    return label


def body_parts(view, masks, shape):
    """Part label map, segment map, surface map and the surface direction theta (deg; 0 = anterior,
    90 = her left, 180 = posterior, 270 = her right) of every body pixel. A limb seen face-on shows its
    `facing` side at the middle and its sides at the outlines: theta = facing + asin(u), u = -1..1 across
    each horizontal run of the part (plus `run_include` parts that lie over it, e.g. the near arm over
    the torso in a profile, so the torso's run spans the whole silhouette)."""
    H, W = shape[:2]
    parts = view["parts"]
    label = part_labels(view, masks, shape)
    names = [p["name"] for p in parts]
    seg = np.full((H, W), -1, np.int16)
    theta = np.zeros((H, W), np.float32)
    surf = np.zeros((H, W), np.int16)
    surf_names = []
    facing = float(view["facing"])
    for i, p in enumerate(parts):
        own = label == i + 1
        if not own.any():
            continue
        runm = own.copy()
        for nm in p.get("run_include", []):
            runm |= (label == names.index(nm) + 1) & poly_mask((H, W), p["poly"])
        u, _ = _runs_u(runm)
        k = float(p.get("smooth_u", 6.0))
        if k > 0:
            num = cv2.GaussianBlur(u * runm, (0, 0), k)
            den = cv2.GaussianBlur(runm.astype(np.float32), (0, 0), k)
            u = np.where(runm, num / np.maximum(den, 1e-3), u)
        th = facing + np.degrees(np.arcsin(np.clip(u, -1, 1))) * float(p.get("u_sign", 1.0))
        sg = _part_segments(p, H, W)
        sname = p.get("surface", "body")
        if sname not in surf_names:
            surf_names.append(sname)
        seg[own] = sg[own]
        theta[own] = th[own]
        surf[own] = surf_names.index(sname) + 1
    return dict(label=label, seg=seg, theta=theta % 360.0, surface=surf, surface_names=surf_names, names=names)


def _facing_weights(theta, side):
    """Weights of the four anatomical directions (sum 1) for surface direction theta (deg) on a part of
    `side` ('L', 'R' or 'C'): A, P, Lat, Med."""
    t = np.radians(theta)
    c, s = np.cos(t), np.sin(t)
    wA = np.maximum(c, 0) ** 2
    wP = np.maximum(-c, 0) ** 2
    wl = np.maximum(s, 0) ** 2           # toward her left
    wr = np.maximum(-s, 0) ** 2          # toward her right
    if side == "L":
        return wA, wP, wl, wr
    if side == "R":
        return wA, wP, wr, wl
    return wA, wP, wl + wr, np.zeros_like(wl)


def factor_fields(view, parts, shape):
    """Zone factor (x L) per pixel for exposed (TAN) and tee-covered skin, before any ramp."""
    H, W = shape[:2]
    Ft = np.zeros((H, W), np.float32)
    Fe = np.zeros((H, W), np.float32)
    for i, p in enumerate(view["parts"]):
        own = parts["label"] == i + 1
        if not own.any():
            continue
        wA, wP, wLat, wMed = _facing_weights(parts["theta"][own], p.get("side", "C"))
        sg = parts["seg"][own]
        for tab, F_ in ((FACTORS_TAN, Ft), (FACTORS_TEE, Fe)):
            vals = np.zeros(own.sum(), np.float32)
            for k, name in enumerate(SEG_ORDER):
                m = sg == k
                if not m.any():
                    continue
                f = tab[name]
                ov = p.get("factor_override", {}).get(name)
                if ov:
                    f = dict(f, **ov)
                vals[m] = f["A"] * wA[m] + f["P"] * wP[m] + f["Lat"] * wLat[m] + f["Med"] * wMed[m]
            F_[own] = vals
    return Ft, Fe


def _blend_within(F, masks_list, sigma):
    """Normalised Gaussian blur of F separately inside each mask (no blur across surfaces)."""
    out = F.copy()
    for m in masks_list:
        if not m.any():
            continue
        mf = m.astype(np.float32)
        num = cv2.GaussianBlur(F * mf, (0, 0), sigma)
        den = cv2.GaussianBlur(mf, (0, 0), sigma)
        out = np.where(m, num / np.maximum(den, 1e-4), out)
    return out.astype(np.float32)


def _seam_blend(fields, surf, masks, sigma=20.0, reach=30.0):
    """Where two surfaces (an arm and the trunk) join with no ink line between them (the shoulder),
    blend their factor fields across the join, so the junction is no density edge."""
    s8 = np.where(surf > 0, surf, 0).astype(np.uint8)
    k = np.ones((5, 5), np.uint8)
    hi = cv2.dilate(s8, k)
    lo = cv2.erode(np.where(surf > 0, s8, 255).astype(np.uint8), k)
    seam = (surf > 0) & ((hi != s8) | (lo != s8)) & (lo != 255) & (hi > 0)
    seam &= ~cv2.dilate(masks["ink"].astype(np.uint8), disk(2)).astype(bool)
    if not seam.any():
        return fields
    w = (1.0 - smoothstep(0.0, reach, edt(seam))).astype(np.float32)
    body = (surf > 0).astype(np.float32)
    out = []
    for F_ in fields:
        num = cv2.GaussianBlur(F_ * body, (0, 0), sigma)
        den = cv2.GaussianBlur(body, (0, 0), sigma)
        G = num / np.maximum(den, 1e-4)
        out.append(np.where(surf > 0, F_ * (1 - w) + G * w, F_).astype(np.float32))
    return out


def _noise(view, shape, seed_off, scale, octaves=3):
    """Deterministic noise field; a view with `mirror_noise_of` uses that view's noise flipped left-right,
    so a mirrored profile gets the mirrored map."""
    H, W = shape[:2]
    seed = int(view.get("noise_seed", view.get("seed", 15000)))
    n = value_noise((H, W), scale, seed + seed_off, octaves=octaves)
    if view.get("mirror_noise", False):
        n = np.ascontiguousarray(n[:, ::-1])
    return n


def fold_mask(view, masks, shape, parts=None):
    """The gluteal-fold crease: hard ink inside the view's fold search zone(s), not on an arm (a hand
    resting on the buttock in a profile)."""
    fz = polys_mask(shape, view.get("fold_zone", []))
    if not fz.any():
        return np.zeros(shape[:2], bool)
    f = masks["ink_hard"] & fz
    if parts is not None:
        arms = [i + 1 for i, p in enumerate(view["parts"]) if p["kind"] == "arm"]
        if arms:
            armm = np.isin(parts["label"], arms)
            f &= ~cv2.dilate(armm.astype(np.uint8), disk(3)).astype(bool)
    n, lab, st, _ = cv2.connectedComponentsWithStats(f.astype(np.uint8), 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, 4] >= 15
    return keep[lab]


def fold_y_of_x(fold, x_range, default_y):
    """y of the fold per column (median of the fold pixels; ends held, gaps interpolated)."""
    ys, xs = np.nonzero(fold)
    x0, x1 = x_range
    X = np.arange(x0, x1)
    if len(xs) < 5:
        return X, np.full(len(X), float(default_y))
    ux = np.unique(xs)
    my = np.array([np.median(ys[xs == x]) for x in ux])
    return X, np.interp(X, ux, my)


def density15(view, masks, shape=None, return_parts=False):
    """The v15 density map (expected dots per 50x50 px) of one view, plus its components."""
    P = V15
    shape = shape or masks["e"].shape
    H, W = shape[:2]
    parts = body_parts(view, masks, shape)
    zone = masks["zone"]
    Ft, Fe = factor_fields(view, parts, shape)
    surfaces = [parts["surface"] == k + 1 for k in range(len(parts["surface_names"]))]
    Ft = _blend_within(Ft, surfaces, P["blend_sigma"])
    Fe = _blend_within(Fe, surfaces, P["blend_sigma"])
    Ft, Fe = _seam_blend([Ft, Fe], parts["surface"], masks)
    # lower back under the hair tips (posterior torso only): x0.5 at the hair, full 35 px below it
    th = parts["theta"]
    post = (np.cos(np.radians(th)) < -0.3) & (parts["seg"] >= SEG_ORDER.index("torso_neck")) & \
        (parts["seg"] <= SEG_ORDER.index("torso_pelvis"))
    if masks["hair_real"].any():
        dh = edt(masks["hair_real"] & masks["fg"])
        fade = P["hair_fade_min"] + (1 - P["hair_fade_min"]) * smoothstep(0, P["hair_fade_px"], dh)
        Ft = np.where(post, Ft * fade, Ft)
    # hands: 0 (palms zero; brief), fading out over the first 25 px past the wrist (no step at the wrist)
    yy = np.arange(H, dtype=np.float32)[:, None]
    for i, p in enumerate(view["parts"]):
        if p["kind"] != "arm":
            continue
        own = parts["label"] == i + 1
        yw = float(p["levels"]["y_wrist"])
        f = 1.0 - smoothstep(yw - 5.0, yw + 25.0, yy) * np.ones((1, W), np.float32)
        Ft = np.where(own, Ft * f, Ft)
        Fe = np.where(own, Fe * f, Fe)
    L = P["L"]
    Ft *= L
    Fe *= L
    # signed distances to the tee and denim edges, inside each surface (the sleeve line lives on the arm,
    # the crop hem and the shorts lines on the trunk)
    tanm = zone == Z_TAN
    d_tee = np.full((H, W), 1e4, np.float32)
    d_den = np.full((H, W), 1e4, np.float32)
    for sm in surfaces:
        region = sm & masks["body_b"]
        if not region.any():
            continue
        tee = (zone == Z_TEE) & region
        # crisp ramp at the shorts lines and at every other still-lying tan line (flip-flop strap marks)
        den = ((zone == Z_DENIM) | (zone == Z_OTHER)) & region
        if tee.any():
            d_tee = np.where(region, _signed_dist(~tee, region), d_tee)
        if den.any():
            d_den = np.where(region, _signed_dist(~den, region), d_den)
    # ramp widths at the tee edges: sleeves and neckline 25 px, crop hem 80 px (soft, Q5); shorts 12 px
    segm = parts["seg"]
    Wt = np.full((H, W), P["W_crop"], np.float32)
    Wt[segm <= SEG_ORDER.index("shoulder")] = P["W_sleeve"]
    Wt[segm == SEG_ORDER.index("torso_neck")] = P["W_neck"]
    Wt = cv2.GaussianBlur(Wt, (0, 0), 6)
    gt = g_ramp(d_tee, Wt)
    D = Fe + (Ft - Fe) * gt                  # TEE side -> the under-tee value; TAN side -> the tan value
    gd = g_ramp(d_den, P["W_denim"])
    D = D * gd
    # butt patch (tanned lower buttock + backs of the thighs, one patch)
    Pp, pinfo = butt_patch(view, masks, parts, d_den, shape)
    D4 = np.power(np.maximum(D, 0), 4) + np.power(np.maximum(Pp, 0), 4)
    Dc = np.power(D4, 0.25)
    patch_share = np.where(Dc > 1e-3, np.power(np.maximum(Pp, 0), 4) / np.maximum(D4, 1e-9), 0).astype(np.float32)
    D_scatter = D.copy()
    D_smooth = Dc.copy()
    # patchiness
    n1 = _noise(view, shape, 21, P["noise_scale"])
    n2 = _noise(view, shape, 22, P["noise_scale2"], octaves=2)
    Dc = Dc * np.exp(P["noise_amp"] * n1 + P["noise_amp2"] * n2)
    # gluteal fold crease
    fold = fold_mask(view, masks, shape, parts)
    if fold.any():
        df = edt(fold)
        ff = 0.5 * smoothstep(P["fold_zero_px"] - 1, P["fold_zero_px"] + 1, df) + \
            0.5 * smoothstep(P["fold_half_px"] - 1.5, P["fold_half_px"] + 1.5, df)
        Dc = Dc * ff
    # zones: freckles only on exposed and tee skin
    ok = (zone == Z_TAN) | (zone == Z_TEE)
    Dc = np.where(ok, Dc, 0).astype(np.float32)
    # outline cap (J4.1): within 25 px of the silhouette, never denser than the face-on value inside
    Dc = outline_cap(Dc, masks["sil_dist"], P["outline_cap_px"], ok)
    Dc = np.minimum(Dc, P["max_map"]).astype(np.float32)
    D_smooth = np.where(ok, D_smooth, 0).astype(np.float32)
    out = dict(dens=Dc, dens_smooth=D_smooth, scatter=D_scatter, F_tan=Ft, F_tee=Fe, g_tee=gt, g_den=gd,
               d_tee=d_tee, d_den=d_den, W_tee=Wt, patch=Pp, patch_share=patch_share, fold=fold, parts=parts,
               patch_info=pinfo, ok=ok)
    return out


def outline_cap(D, ds, cap_px, ok):
    """D(p) = min(D(p), D(p + (cap_px - ds) n)), n = inward normal of the silhouette, for ds < cap_px."""
    H, W = D.shape
    sm = cv2.GaussianBlur(ds.astype(np.float32), (0, 0), 2.0)
    gy, gx = np.gradient(sm)
    nrm = np.sqrt(gx * gx + gy * gy) + 1e-6
    step = np.clip(cap_px - ds, 0, cap_px)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx = (xx + gx / nrm * step).astype(np.float32)
    my = (yy + gy / nrm * step).astype(np.float32)
    # sample a version of D where non-ok pixels take the nearest ok value (so a sample that lands on ink
    # or a covered strip does not read as 0)
    Dn = D.copy()
    samp = cv2.remap(Dn, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sok = cv2.remap(ok.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) > 0.5
    capped = np.where((ds < cap_px) & sok, np.minimum(D, samp), D)
    return capped.astype(np.float32)


def butt_patch(view, masks, parts, d_den, shape):
    """L1/L6 butt patch (map dots per 50x50): on TAN skin inside the view's patch zone, butt_peak on the
    tanned lower buttock (above the gluteal fold), fading down the backs of the thighs to 0 by about
    mid-thigh (where the scatter takes over), weighted by the surface direction (straight back 1, outer side
    0.30, inner side 0.35, front 0), thinned toward the cleft (0.35) and empty at the crotch end, and
    ramped at the shorts line (the g(d) of density15 is applied to the sum)."""
    P = V15
    H, W = shape[:2]
    zone_poly = view.get("patch_zone")
    info = {}
    if not zone_poly:
        return np.zeros((H, W), np.float32), info
    pz = polys_mask((H, W), zone_poly) & (masks["zone"] == Z_TAN)
    if not pz.any():
        return np.zeros((H, W), np.float32), info
    LMk = view.get("landmarks", {})
    fold = fold_mask(view, masks, shape, parts)
    ys, xs = np.nonzero(pz)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    X, fy = fold_y_of_x(fold, (x0, x1), LMk.get("fold_y_default", ys.min()))
    yfold = np.zeros(W, np.float32)
    yfold[x0:x1] = fy
    knee_y = float(LMk["knee_y"])
    yy = np.arange(H, dtype=np.float32)[:, None]
    t = (yy - yfold[None, :]) / np.maximum(knee_y - yfold[None, :], 50.0)
    h = 1.0 - smoothstep(P["patch_fade_t"][0], P["patch_fade_t"][1], t)
    # surface direction weight
    th = parts["theta"]
    phi = np.abs(((th - 180.0) + 180.0) % 360.0 - 180.0)          # 0 = straight back
    side_sign = np.sin(np.radians(th))                             # + toward her left
    lab = parts["label"]
    side = np.zeros((H, W), np.float32)
    for i, p in enumerate(view["parts"]):
        s = {"L": 1.0, "R": -1.0}.get(p.get("side", "C"), 0.0)
        side[lab == i + 1] = s
    # lateral = toward the part's own side; torso ('C'): both sides are lateral
    is_lat = np.where(side == 0, True, np.sign(side_sign) == np.sign(side))
    full = P["patch_phi_full"]

    def taper(phi, v90, zero):
        a = np.where(phi <= full, 1.0,
                     np.where(phi <= 90, v90 + (1 - v90) * 0.5 * (1 + np.cos(np.pi * (phi - full) / (90 - full))),
                              v90 * 0.5 * (1 + np.cos(np.pi * np.clip((phi - 90) / (zero - 90), 0, 1)))))
        return a
    a = np.where(is_lat, taper(phi, P["patch_lat"], P["patch_lat_zero"]),
                 taper(phi, P["patch_med"], P["patch_med_zero"]))
    Pp = P["butt_peak"] * h * a
    # only on the trunk and the legs (never on a hand resting on the buttock)
    okp = np.isin(lab, [i + 1 for i, p in enumerate(view["parts"]) if p["kind"] in ("torso", "leg")])
    Pp = np.where(okp, Pp, 0)
    # cleft and crotch end (back view)
    if view.get("cleft"):
        dc = dist_to_polyline((H, W), view["cleft"])
        c = P["cleft_min"] + (1 - P["cleft_min"]) * smoothstep(P["cleft_start_px"], P["cleft_full_px"], dc)
        Pp = Pp * c
    if view.get("crotch_end"):
        m = np.zeros((H, W), bool)
        for (cx, cy) in view["crotch_end"]:
            cv2.circle(m.view(np.uint8), (int(round(cx)), int(round(cy))), 1, 1, -1)
        dce = edt(m)
        Pp = Pp * smoothstep(P["crotch_zero_px"], P["crotch_zero_px"] + P["crotch_fade_px"], dce)
    Pp = np.where(pz & okp, Pp, 0).astype(np.float32)
    # the patch zone's own edge: soften so the polygon is never a density edge
    Pp = _blend_within(Pp, [(masks["zone"] == Z_TAN) & okp], 6.0) * (pz & okp)
    info = dict(knee_y=knee_y, fold_px=int(fold.sum()), yfold_range=[float(fy.min()), float(fy.max())],
                t=np.where(pz, t, np.nan).astype(np.float32), phi=phi.astype(np.float32))
    return Pp.astype(np.float32), info


# ----------------------------------------------------------------------------------------------
# v15 point process
# ----------------------------------------------------------------------------------------------
def _thomas_children(par, rng, k_fn, sig_rng):
    out = []
    for (px, py) in par:
        k = int(k_fn())
        sg = rng.uniform(*sig_rng)
        out.append(np.array([[px, py]]) + rng.normal(0, sg, (k, 2)))
    return np.concatenate(out, 0) if out else np.zeros((0, 2))


def sample_field(dd, masks, seed, oversample=1.10):
    """Dots for one view's map. Two styles mixed by the patch share at each pixel:
      patch  - the v14b-calibrated crescent stipple (loose share 0.35 -> 0.80 with density, clusters of
               1 + Poisson(2.2) at 1.8-4.2 px, tone mix 0.22 / 0.40 / 0.38 dark / typical / faint);
      scatter - loose dots plus loose clusters of 3-6 dots 8-15 px across (J4.1 sparse rule; the loose
               share rises from 0.12 to 0.62 between map 10 and 40), a little fainter (0.14 / 0.46 / 0.40).
    Near the silhouette the dots are flattened along it (J4.1). Returns N x 10 (DOT_FIELDS, kind 0)."""
    rng = np.random.default_rng(int(seed))
    dens = np.maximum(dd["dens"].astype(np.float64), 0)
    ps = dd["patch_share"].astype(np.float64)
    PS, SS = PATCH_SAMPLE, SCATTER_SAMPLE
    lam = dens / WIN_AREA
    lf_p = PS["loose_lo"] + (PS["loose_hi"] - PS["loose_lo"]) * np.clip(dens / PS["ref"], 0, 1) ** 1.5
    lf_s = SS["loose_lo"] + (SS["loose_hi"] - SS["loose_lo"]) * smoothstep(SS["d_lo"], SS["d_hi"], dens)
    lf = ps * lf_p + (1 - ps) * lf_s
    lam_l = lam * lf * oversample
    lam_cp = lam * (1 - lf) * ps * oversample
    lam_cs = lam * (1 - lf) * (1 - ps) * oversample
    pts = [_sample_positions(lam_l, rng.poisson(lam_l.sum()), rng)]
    km = PS["k_mean"]
    par = _sample_positions(lam_cp, rng.poisson(lam_cp.sum() / km), rng)
    pts.append(_thomas_children(par, rng, lambda: 1 + rng.poisson(km - 1), PS["sigma"]))
    k0, k1 = SS["k_range"]
    par = _sample_positions(lam_cs, rng.poisson(lam_cs.sum() / (0.5 * (k0 + k1))), rng)
    pts.append(_thomas_children(par, rng, lambda: rng.integers(k0, k1 + 1), SS["sigma"]))
    P_ = np.concatenate(pts, 0)
    H, W = dens.shape
    ok = (P_[:, 0] >= 0) & (P_[:, 0] < W) & (P_[:, 1] >= 0) & (P_[:, 1] < H)
    P_ = P_[ok]
    xi, yi = P_[:, 0].astype(int), P_[:, 1].astype(int)
    dv = dens[yi, xi]
    keep = dv > 0.05
    P_, dv = P_[keep], dv[keep]
    order = rng.permutation(len(P_))
    P_, dv = P_[order], dv[order]
    n = len(P_)
    if n == 0:
        return np.zeros((0, len(DOT_FIELDS)), np.float32)
    xi, yi = P_[:, 0].astype(int), P_[:, 1].astype(int)
    psd = ps[yi, xi]
    sm, ss_ = CAL["size_median"], CAL["size_sigma_log"]
    dn = np.clip(dv / max(CAL["butt_peak"], 1e-6), 0, 1.2)
    d = np.exp(rng.normal(np.log(sm), ss_, n)) * (1 + CAL["size_density_gain"] * (dn - 0.5))
    d = np.clip(d, CAL["size_min"], CAL["size_max"])
    u = rng.random(n)
    zs = (np.log(d) - np.log(sm)) / max(ss_, 1e-3)
    u = np.clip(u + 0.12 * zs, 0, 0.9999)
    tm = np.array(PS["tone_mix"])[None] * psd[:, None] + np.array(SS["tone_mix"])[None] * (1 - psd[:, None])
    c0, c1 = tm[:, 0], tm[:, 0] + tm[:, 1]
    tone = np.where(u > 1 - c0, 1.0, np.where(u > 1 - c1, 0.5, 0.0))
    tone = np.clip(tone + rng.normal(0, 0.12, n), 0, 1)
    d = np.clip(np.where(tone < 0.25, d * CAL["faint_size_factor"], d), CAL["size_min"], CAL["size_max"])
    aspect = 1.0 + np.abs(rng.normal(0, 0.22, n))
    angle = rng.uniform(0, np.pi, n)
    # flatten along the silhouette (J4.1): aspect up to 1 + flatten_aspect at the outline
    ds = masks["sil_dist"]
    sm_ds = cv2.GaussianBlur(ds.astype(np.float32), (0, 0), 2.0)
    gy, gx = np.gradient(sm_ds)
    dsv = ds[yi, xi]
    near = dsv < V15["outline_cap_px"]
    tgt = 1 + V15["flatten_aspect"] * np.clip(1 - dsv / V15["outline_cap_px"], 0, 1) ** 0.8
    tgt = tgt * rng.uniform(0.85, 1.05, n)
    aspect = np.where(near, np.maximum(aspect, tgt), aspect)
    tang = np.arctan2(gx[yi, xi], -gy[yi, xi]) % np.pi
    angle = np.where(near, tang + rng.normal(0, 0.15, n), angle)
    hue = np.clip(rng.normal(0, 0.45, n), -1, 1)
    lobes = np.where(d > 1.7, rng.choice([0, 1, 1, 2], n), np.where(rng.random(n) < 0.25, 1, 0))
    lobes = np.where(near, np.minimum(lobes, 1), lobes)
    lseed = rng.integers(0, 2 ** 31 - 1, n)
    D = np.stack([P_[:, 0], P_[:, 1], d, aspect, angle, tone, hue, lobes, lseed.astype(np.float64),
                  np.zeros(n)], 1)
    # no stacked centres: closer than min_sep_factor * (r1 + r2) -> the smaller one goes
    D = D[np.argsort(-D[:, 2], kind="stable")]
    msf = CAL["min_sep_factor"]
    from scipy.spatial import cKDTree
    tree = cKDTree(D[:, :2])
    pairs = tree.query_pairs(msf * CAL["size_max"], output_type="ndarray")
    dead = np.zeros(len(D), bool)
    if len(pairs):
        pairs = pairs[np.lexsort((pairs[:, 1], pairs[:, 0]))]
        dd2 = ((D[pairs[:, 0], :2] - D[pairs[:, 1], :2]) ** 2).sum(1)
        lim = (msf * (D[pairs[:, 0], 2] + D[pairs[:, 1], 2]) / 2) ** 2
        close = pairs[dd2 < lim]
        for a, b in close:                      # a < b: a is the larger (sorted by size)
            if not dead[a]:
                dead[b] = True
    D = D[~dead]
    D = D[np.lexsort((D[:, 0], D[:, 1]))]
    return D.astype(np.float32)


# ----------------------------------------------------------------------------------------------
# covered-skin spots and moles (J4.3; L2)
# ----------------------------------------------------------------------------------------------
def spot_sites(view):
    """The anatomical spot / mole sites, the same in every view (drawn from view['spot_seed'] in a fixed
    order): list of dict(site, kind, theta, v, d, contrast, aspect, angle)."""
    rng = np.random.default_rng(int(view.get("spot_seed", 15777)))
    sites = view.get("spot_sites", {})
    out = []
    for name in ("cheek_L", "cheek_R"):
        s = sites.get(name)
        if not s:
            continue
        ns = int(rng.integers(s["spots"][0], s["spots"][1] + 1))
        kinds = [KIND_SPOT] * ns + ([KIND_MOLE] if rng.random() < s["mole_p"] else [])
        mine = []
        for k in kinds:
            for _try in range(20):       # sites on one cheek well apart (random, not a pair)
                st_ = _draw_site(rng, name, s, k)
                if all(abs(st_["theta"] - o["theta"]) / 25.0 + abs(st_["v"] - o["v"]) / 0.25 >= 1.0 for o in mine):
                    break
            mine.append(st_)
        out.extend(mine)
    g = view.get("groin", {})
    gs = [nm for nm in ("hip_L", "hip_R") if nm in sites]
    if g and gs:
        ns = int(rng.integers(g["spots"][0], g["spots"][1] + 1))
        kinds = [KIND_SPOT] * ns + ([KIND_MOLE] if rng.random() < g["mole_p"] else [])
        for k in kinds:
            nm = gs[int(rng.integers(0, len(gs)))]
            out.append(_draw_site(rng, nm, sites[nm], k))
    return out


def _draw_site(rng, name, s, kind):
    th = float(rng.uniform(*s["theta"]))
    v = float(rng.uniform(*s["v"]))
    if kind == KIND_MOLE:
        d, c = float(rng.uniform(*SPOT_PARAMS["mole_d"])), 0.0
        asp = float(rng.uniform(1.0, 1.15))
    else:
        d, c = float(rng.uniform(*SPOT_PARAMS["spot_d"])), float(rng.uniform(*SPOT_PARAMS["spot_contrast"]))
        asp = float(rng.uniform(1.0, 1.25))
    return dict(site=name, kind=int(kind), theta=th, v=v, d=d, contrast=c, aspect=asp,
                angle=float(rng.uniform(0, np.pi)), lseed=int(rng.integers(0, 2 ** 31 - 1)))


def place_spots(view, masks, dd):
    """Place the view's visible spot sites on covered (DENIM-zone) skin: at the pixel of the site's
    spot region whose surface direction and relative height best match the site, at least 15 px from
    the cleft, any hem, tan line, ink line or outline. A site this view does not show is skipped.
    Returns (N x 10 dots, info list)."""
    H, W = masks["zone"].shape
    parts = dd["parts"]
    regions = view.get("spot_regions", {})
    den = masks["zone"] == Z_DENIM
    bad = ~den | masks["ink"] | masks["bg"] | masks["nodot"] | masks["hair"]
    bad |= masks["occ_clothed"] & ~cv2.erode(masks["occ_clothed"].astype(np.uint8), disk(1)).astype(bool)
    bad |= masks["vis_clothed"]                 # the pale strips the clothed image shows: no spots there
    if view.get("cleft"):
        bad |= polyline_mask((H, W), view["cleft"], 1.0)
    clear = edt(bad) >= V15["spot_clear_px"]
    out, info = [], []
    used = []
    for site in spot_sites(view):
        reg = [r for r in regions.values() if r["site"] == site["site"]]
        if not reg:
            continue
        pm = poly_mask((H, W), reg[0]["poly"])
        cand = pm & den & masks["vis_bare"] & clear
        for (ux, uy) in used:
            cv2.circle(cand.view(np.uint8), (int(ux), int(uy)), 40, 0, -1)
        if cand.sum() < 5:
            info.append(dict(site=site["site"], kind=site["kind"], placed=False, why="no clear covered skin"))
            continue
        col = pm & den & masks["body_b"]
        ys, xs = np.nonzero(cand)
        top = np.full(W, np.nan)
        bot = np.full(W, np.nan)
        cy, cx = np.nonzero(col)
        if len(cx):
            for x in np.unique(xs):
                yy = cy[cx == x]
                if len(yy):
                    top[x], bot[x] = yy.min(), yy.max()
        v = (ys - top[xs]) / np.maximum(bot[xs] - top[xs], 20)
        th = parts["theta"][ys, xs]
        dth = np.abs((th - site["theta"] + 180) % 360 - 180)
        cost = (dth / 20.0) ** 2 + ((v - site["v"]) / 0.2) ** 2
        j = int(np.nanargmin(cost))
        if not np.isfinite(cost[j]) or cost[j] > 2.5:
            info.append(dict(site=site["site"], kind=site["kind"], placed=False, why="site not in view",
                             best_cost=float(cost[j]) if np.isfinite(cost[j]) else None))
            continue
        x, y = float(xs[j]) + 0.5, float(ys[j]) + 0.5
        used.append((x, y))
        tone = site["contrast"]
        out.append([x, y, site["d"], site["aspect"], site["angle"], tone, 0.0, 0, site["lseed"], site["kind"]])
        info.append(dict(site=site["site"], kind=site["kind"], placed=True, x=x, y=y, theta=float(th[j]),
                         v=float(v[j]), d=site["d"], contrast=site["contrast"]))
    D = np.array(out, np.float32).reshape(-1, len(DOT_FIELDS))
    return D, info


# ----------------------------------------------------------------------------------------------
# tidy: garments, lines, clumps, rows, lone specks, zero zones
# ----------------------------------------------------------------------------------------------
def fit_to_clothing(dots, masks, sliver=None, max_shift=4.0):
    """A dot at a hem is cut by it (tucked under the cuff, as in the comic); only a dot of which just a
    sliver would show is moved (in the field, so in both images) fully under the garment or dropped.
    Returns (dots, n_moved, n_dropped)."""
    if sliver is None:
        sliver = CAL["clothing_sliver_frac"]
    occ = masks["occ_clothed"]
    if not occ.any() or len(dots) == 0:
        return dots, 0, 0
    sdist = (edt(occ) - edt(~occ)).astype(np.float32)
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
            continue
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


def _drawn_idx(D, ko):
    """Indices of dots whose footprint is clear of the keep-out mask (= drawn by render_layer)."""
    out = []
    for i, row in enumerate(D):
        m, x0, y0, foot = dot_footprint(row)
        n, hit = _footprint_hits(foot, x0, y0, ko)
        if n == int(foot.sum()) and n > 0 and hit == 0:
            out.append(i)
    return np.array(out, int)


def _clusters(xy, link=6.0):
    """Single-linkage groups of points closer than `link` px (KD-tree)."""
    n = len(xy)
    if n == 0:
        return []
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    pr = cKDTree(xy).query_pairs(link, output_type="ndarray")
    if len(pr) == 0:
        return [np.array([i]) for i in range(n)]
    A = coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(n, n))
    k, lab = connected_components(A, directed=False)
    order = np.argsort(lab, kind="stable")
    cuts = np.nonzero(np.diff(lab[order]))[0] + 1
    return [g for g in np.split(order, cuts)]


def find_line_clusters(xy, line_dist, dens_at, link=6.0, min_size=3, near=6.0, sparse_below=25.0):
    """Clumps (>= min_size dots chained within `link` px) centred within `near` px of a tan step,
    garment edge or ink line, where the field is light (< sparse_below): there a clump on the line
    reads as a smudge along it. (In the dense patch clumps are the stipple itself.)"""
    H, W = line_dist.shape
    bad = []
    for g in _clusters(xy, link):
        if len(g) < min_size:
            continue
        c = xy[g].mean(0)
        xi, yi = min(max(int(c[0]), 0), W - 1), min(max(int(c[1]), 0), H - 1)
        if line_dist[yi, xi] < near and float(np.mean(dens_at[g])) < sparse_below:
            bad.append(g)
    return bad


def find_rows(xy, lines, dens, within=50.0, band=4.0, span=50.0, min_n=5, max_angle=20.0):
    """Rows parallel to a line, RELATIVE to what the map expects: >= min_n dots within +-band px of a
    straight line through a dot, parallel (within max_angle deg) to the nearest line, spread over at most
    `span` px, within `within` px of that line, AND more than the map expects in that strip
    (n >= exp + 3 sqrt(exp) + 1). Returns a list of index arrays."""
    if len(xy) < min_n or not lines.any():
        return []
    from scipy.spatial import cKDTree
    H, W = lines.shape
    dl = edt(lines)
    sm = cv2.GaussianBlur(dl.astype(np.float32), (0, 0), 3.0)
    gy, gx = np.gradient(sm)
    xi = np.clip(xy[:, 0].astype(int), 0, W - 1)
    yi = np.clip(xy[:, 1].astype(int), 0, H - 1)
    near = dl[yi, xi] < within
    nv = np.stack([gx[yi, xi], gy[yi, xi]], 1)
    nv = nv / (np.linalg.norm(nv, axis=1, keepdims=True) + 1e-9)
    cosmax = math.cos(math.radians(max_angle))
    tree = cKDTree(xy)
    rows = []
    dsm = cv2.GaussianBlur(dens.astype(np.float32), (0, 0), 6)
    for i in np.nonzero(near)[0]:
        idx = np.array(tree.query_ball_point(xy[i], span / 2 + band), int)
        if len(idx) < min_n:
            continue
        t = np.array([-nv[i, 1], nv[i, 0]])
        d = xy[idx] - xy[i]
        along = d @ t
        perp = d @ nv[i]
        sel = near[idx] & (np.abs(perp) <= band) & (np.abs(along) <= span / 2) & (np.abs(nv[idx] @ nv[i]) >= cosmax)
        n = int(sel.sum())
        if n < min_n:
            continue
        exp = float(dsm[yi[i], xi[i]]) / WIN_AREA * (2 * band) * span
        if n >= exp + 3 * math.sqrt(max(exp, 0)) + 1:
            rows.append(idx[sel])
    out = []
    for r in sorted(rows, key=len, reverse=True):
        if not any(len(set(r.tolist()) & set(o.tolist())) >= 3 for o in out):
            out.append(r)
    return out


def find_lone(xy, dens_at, max_nn=30.0, sparse=3.0):
    """Dots where the map is very light (< `sparse`) with no neighbour within max_nn px: dust."""
    if len(xy) == 0:
        return np.zeros(0, int)
    if len(xy) == 1:
        return np.array([0]) if dens_at[0] < sparse else np.zeros(0, int)
    nn, _ = _nn(xy)
    return np.nonzero((nn > max_nn) & (dens_at < sparse))[0]


def freckle_visible(masks):
    """Where freckles (kind 0) may show in the bare image: visible skin of the TAN and TEE zones."""
    z = masks["zone"]
    return masks["vis_bare"] & ((z == Z_TAN) | (z == Z_TEE))


def spot_visible(masks):
    return masks["vis_bare"] & (masks["zone"] == Z_DENIM)


def zero_guard(D, masks, dd, view):
    """Drop dots that would touch a zero zone (pale strips, untanned skin under a garment, OTHER,
    no-dot areas), sit within 3 px of the gluteal fold or within 20 px of a crotch end."""
    if len(D) == 0:
        return D, 0
    H, W = masks["zone"].shape
    z = masks["zone"]
    zero = masks["skin_b"] & ~((z == Z_TAN) | (z == Z_TEE))
    keep = np.ones(len(D), bool)
    for i, row in enumerate(D):
        m, x0, y0, foot = dot_footprint(row)
        n, hit = _footprint_hits(foot, x0, y0, zero)
        if hit > 0:
            keep[i] = False
    xi = np.clip(D[:, 0].astype(int), 0, W - 1)
    yi = np.clip(D[:, 1].astype(int), 0, H - 1)
    if dd["fold"].any():
        keep &= edt(dd["fold"])[yi, xi] > V15["fold_zero_px"]
    for (cx, cy) in view.get("crotch_end", []):
        keep &= np.hypot(D[:, 0] - cx, D[:, 1] - cy) > V15["crotch_zero_px"]
    return D[keep], int((~keep).sum())


def tidy15(D, dd, masks, view, seed, max_iter=6):
    """Fit the sampled field to the images (both images keep sharing it):
      1. dots cut to a sliver by a garment edge (clothed image) move fully under it or go;
      2. where the field is light (< 25 map): clumps of 3+ dots on a tan step, garment edge or ink line,
         and rows parallel to one beyond what the map expects there, are re-placed by the map;
      3. lone specks where the map is very light (< 3) are dropped;
      4. nothing touches a zero zone, the fold crease (3 px) or a crotch end.
    Deterministic for a given seed. Returns (dots, info)."""
    rng = np.random.default_rng(int(seed) + 101)
    dens = dd["dens"]
    info = dict(moved_hem=0, dropped_hem=0, replaced_clumps=0, replaced_rows=0, dropped_lone=0, dropped_zero=0)
    D, info["dropped_zero"] = zero_guard(D, masks, dd, view)
    D, mv, dr = fit_to_clothing(D, masks)
    info["moved_hem"], info["dropped_hem"] = mv, dr
    H, W = dens.shape
    vis_f = freckle_visible(masks)
    ko_b = keepout_mask(vis_f)
    lines = masks["hem"] | masks["tan_step"] | masks["ink"]
    ldist = edt(lines)
    # replacement keeps the distance to EACH kind of line (garment edge in the clothed image; tan step or
    # ink in the bare image), so a band next to a hem keeps its density and does not feed the ink lines
    ld_h = edt(masks["hem"]) if masks["hem"].any() else np.full(dens.shape, 1e6, np.float32)
    ld_o = edt(masks["tan_step"] | masks["ink"])
    REACH = 30.0
    lam = np.where((ldist < 12) | ~vis_f, 0, dens).astype(np.float64)

    lam_all = np.where(vis_f, dens, 0).astype(np.float64)

    def replace(idx):
        """Move dots out of a clump / row to elsewhere at the SAME distance from the lines (so the band
        next to a line keeps its density), at least 25 px from where they were."""
        if len(idx) == 0:
            return
        for i in idx:
            x, y = float(D[i, 0]), float(D[i, 1])
            yc, xc = min(max(int(y), 0), H - 1), min(max(int(x), 0), W - 1)
            d0 = float(ldist[yc, xc])
            y0, y1 = max(0, int(y) - 120), min(H, int(y) + 121)
            x0, x1 = max(0, int(x) - 120), min(W, int(x) + 121)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            far = ((yy - y) ** 2 + (xx - x) ** 2) >= 25.0 ** 2
            band = np.ones((y1 - y0, x1 - x0), bool)
            for ld in (ld_h, ld_o):
                dk = float(ld[yc, xc])
                lk = ld[y0:y1, x0:x1]
                band &= (np.abs(lk - dk) <= 1.5) if dk < REACH else (lk >= REACH - 1.5)
            sub = lam_all[y0:y1, x0:x1] * band * far
            if sub.sum() <= 0:
                # no spot at the same distance from both kinds of line: keep the distance to the nearest
                sub = lam_all[y0:y1, x0:x1] * (np.abs(ldist[y0:y1, x0:x1] - d0) <= 1.5) * far
            if sub.sum() <= 0:
                continue
            P_ = _sample_positions(sub, 1, rng)
            D[i, 0], D[i, 1] = P_[0, 0] + x0, P_[0, 1] + y0
    for it in range(max_iter):
        changed = False
        kb = _drawn_idx(D, ko_b)
        if len(kb):
            xy = D[kb, :2].astype(np.float64)
            da = dens[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)]
            for g in find_line_clusters(xy, ldist, da):
                order = g[np.argsort(-D[kb[g], 2])]
                replace(kb[order[1:]])
                info["replaced_clumps"] += len(order) - 1
                changed = True
            for r in find_rows(xy, masks["hem"] | masks["tan_step"], dens):
                replace(kb[r[2:]])
                info["replaced_rows"] += len(r) - 2
                changed = True
        # the clothed image shows a subset: a clump / row can appear there along a hem
        kcl = _drawn_idx(D, ko_b) if not changed else np.zeros(0, int)
        if len(kcl):
            vcm = masks["vis_clothed"]
            hitc = np.array([_footprint_hits(dot_footprint(D[i])[3], *dot_footprint(D[i])[1:3], vcm)[1] > 0
                             for i in kcl], bool)
            kcl = kcl[hitc]
        if len(kcl):
            xy = D[kcl, :2].astype(np.float64)
            da = dens[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)]
            for g in find_line_clusters(xy, ldist, da):
                order = g[np.argsort(-D[kcl[g], 2])]
                replace(kcl[order[1:]])
                info["replaced_clumps"] += len(order) - 1
                changed = True
            for r in find_rows(xy, masks["hem"] | masks["tan_step"], dens):
                replace(kcl[r[2:]])
                info["replaced_rows"] += len(r) - 2
                changed = True
        if changed:
            D, z = zero_guard(D, masks, dd, view)
            info["dropped_zero"] += z
            D, mv, dr = fit_to_clothing(D, masks)
            info["moved_hem"] += mv
            info["dropped_hem"] += dr
            continue
        drop = set()
        for vis in (vis_f, vis_f & masks["vis_clothed"]):
            k = _drawn_idx(D, keepout_mask(vis))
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
# apply: one field per view, one layer into both images
# ----------------------------------------------------------------------------------------------
def load_view(path_or_name):
    p = path_or_name
    if not os.path.exists(p):
        p = os.path.join(HERE, "maps", path_or_name + ".json")
    with open(p) as f:
        return json.load(f)


def check_shapes(view, clothed, bare):
    H, W = view["shape"]
    for nm, im in (("clothed", clothed), ("bare", bare)):
        if im.shape[0] != H or im.shape[1] != W:
            raise ValueError("%s image is %dx%d, the %s view json is for %dx%d" %
                             (nm, im.shape[1], im.shape[0], view["name"], W, H))


def apply_pair15(clothed, bare, dots, masks):
    """Render ONE layer from the bare image's skin and lines (freckles on TAN/TEE skin, spots and moles
    on covered skin) and multiply it into the bare image, and into the clothed image wherever the
    clothed image shows that skin. Skin visible in both images gets identical changes."""
    D = as_dots(dots)
    fr = np.nonzero(D[:, 9] == KIND_FRECKLE)[0]
    sp = np.nonzero(D[:, 9] != KIND_FRECKLE)[0]
    shape = bare.shape
    lf, af, kf = render_layer(shape, D[fr], freckle_visible(masks), masks["tanw"])
    ls, as_, ks = render_layer(shape, D[sp], spot_visible(masks), masks["tanw"], clear_px=1.0)
    logm = lf + ls
    alpha = 1 - (1 - af) * (1 - as_)
    kept = np.concatenate([fr[kf] if len(kf) else np.zeros(0, int), sp[ks] if len(ks) else np.zeros(0, int)])
    vb, vc = masks["vis_bare"], masks["vis_clothed"]
    ob = apply_layer(bare, logm, vb)
    oc = apply_layer(clothed, logm, vc)
    kc = []
    for i in kept:
        m, x0, y0, foot = dot_footprint(D[i])
        n, hit = _footprint_hits(foot, x0, y0, vc)
        if hit > 0:
            kc.append(i)
    return dict(clothed=oc, bare=ob, kept_clothed=np.array(kc, int), kept_bare=np.sort(kept),
                alpha_bare=alpha * vb, alpha_clothed=alpha * vc, layer=(logm * vb[..., None]).astype(np.float32))


def apply_view15(view, clothed, bare, dots=None, masks=None, seed_offset=0):
    """The whole v15 pipeline for one view: read the images (zones, lines, parts), build the density map,
    sample and tidy the dots (or reuse `dots`), place the covered-skin spots, render one layer into both
    images, measure. Returns a dict (clothed, bare, dots, spots, dens, masks, dd, layer, kept_*, tidy)."""
    check_shapes(view, clothed, bare)
    cc, cb = clothed[..., :3].copy(), bare[..., :3].copy()
    if masks is None:
        masks = view_masks15(cc, cb, view)
    dd = density15(view, masks)
    seed = int(view.get("seed", 15000)) + int(seed_offset)
    if dots is None:
        D = sample_field(dd, masks, seed)
        D, tidy = tidy15(D, dd, masks, view, seed)
        S, sinfo = place_spots(view, masks, dd)
        allD = np.concatenate([D, S], 0) if len(S) else D
    else:
        allD = as_dots(dots)
        tidy, sinfo = dict(reused=True), []
    res = apply_pair15(cc, cb, allD, masks)
    res.update(dict(clean_clothed=cc, clean_bare=cb, dots=allD, dens=dd["dens"], masks=masks, dd=dd,
                    tidy=tidy, spots=sinfo, view=view))
    return res


def save_layer(path, layer, masks=None):
    nz = np.nonzero(np.abs(layer).max(-1) > 0)
    y0, y1, x0, x1 = ((nz[0].min(), nz[0].max() + 1, nz[1].min(), nz[1].max() + 1) if len(nz[0]) else (0, 0, 0, 0))
    extra = {}
    if masks is not None:
        extra = dict(vis_bare=masks["vis_bare"][y0:y1, x0:x1], vis_clothed=masks["vis_clothed"][y0:y1, x0:x1])
    np.savez_compressed(path, layer=layer[y0:y1, x0:x1], box=np.array([y0, y1, x0, x1]),
                        shape=np.array(layer.shape), **extra)


def load_layer(path):
    z = np.load(path)
    L = np.zeros(tuple(z["shape"]), np.float32)
    y0, y1, x0, x1 = z["box"]
    L[y0:y1, x0:x1] = z["layer"]
    return L


# ----------------------------------------------------------------------------------------------
# measurements
# ----------------------------------------------------------------------------------------------
BUCKETS = ["A", "P", "Lat", "Med"]


def zone_keys(view, dd, masks):
    """Per-pixel zone key index and the key names: '<segment>/<direction>/<tan|tee>' (direction = the
    largest of the anterior / posterior / lateral / medial weights of the surface direction)."""
    parts = dd["parts"]
    H, W = masks["zone"].shape
    key = np.full((H, W), -1, np.int32)
    names = []
    z = masks["zone"]
    for i, p in enumerate(view["parts"]):
        own = (parts["label"] == i + 1) & ((z == Z_TAN) | (z == Z_TEE))
        if not own.any():
            continue
        wA, wP, wLat, wMed = _facing_weights(parts["theta"][own], p.get("side", "C"))
        b = np.argmax(np.stack([wA, wP, wLat, wMed], 0), 0)
        sg = parts["seg"][own]
        ex = np.where(z[own] == Z_TEE, 1, 0)
        codes = (np.maximum(sg, 0) * 4 + b) * 2 + ex
        vals = np.zeros(own.sum(), np.int32)
        for c in np.unique(codes):
            nm = "%s/%s/%s" % (SEG_ORDER[c // 8], BUCKETS[(c // 2) % 4], "tee" if c % 2 else "tan")
            if nm not in names:
                names.append(nm)
            vals[codes == c] = names.index(nm)
        key[own] = vals
    return key, names


def dominant_weight(view, dd):
    """Largest of the four direction weights per pixel (1 = the surface faces purely one way)."""
    parts = dd["parts"]
    out = np.zeros(parts["label"].shape, np.float32)
    for i, p in enumerate(view["parts"]):
        own = parts["label"] == i + 1
        if own.any():
            w = _facing_weights(parts["theta"][own], p.get("side", "C"))
            out[own] = np.max(np.stack(w, 0), 0)
    return out


def _det_xy(before, after, mask):
    """Dots the render added, as the 1x detector sees them (features already in `before` excluded)."""
    if mask.sum() < 200:
        return np.zeros((0, 2)), []
    det_all = detect_dots(after, mask, min_contrast=8, max_d=6)
    det0 = detect_dots(before, mask, min_contrast=8, max_d=6)
    if det0:
        p0 = np.array([[d["x"], d["y"]] for d in det0])
        det = [d for d in det_all if np.min(np.hypot(p0[:, 0] - d["x"], p0[:, 1] - d["y"])) > 2.0]
    else:
        det = det_all
    return np.array([[d["x"], d["y"]] for d in det]).reshape(-1, 2), det


def named_regions(view, res):
    """Regions for the comic comparison and the checks (bare-image visible skin)."""
    masks, dd = res["masks"], res["dd"]
    vis = freckle_visible(masks)
    P = V15
    out = {}
    pp = dd["patch"]
    if pp.max() > 0:
        out["patch_core"] = vis & (pp >= 0.85 * P["butt_peak"]) & (masks["zone"] == Z_TAN)
        t = dd["patch_info"].get("t")
        phi = dd["patch_info"].get("phi")
        if t is not None:
            legs = np.isin(dd["parts"]["label"], [i + 1 for i, p in enumerate(view["parts"]) if p["kind"] == "leg"])
            back = legs & (phi <= 45) & vis
            out["thigh_back_upper"] = back & (t >= 0.0) & (t < 0.2)
            out["thigh_back_mid"] = back & (t >= 0.5) & (t < 0.65)
            out["thigh_back_low"] = back & (t >= 0.75) & (t < 0.95)
    return out


def stats15(view, res, detect=True):
    masks, dd = res["masks"], res["dd"]
    D = as_dots(res["dots"])
    H, W = masks["zone"].shape
    dens, dsm = dd["dens"], dd["dens_smooth"]
    kb = res["kept_bare"]
    kc = res["kept_clothed"]
    Db = D[kb] if len(kb) else np.zeros((0, len(DOT_FIELDS)), np.float32)
    Dc = D[kc] if len(kc) else np.zeros((0, len(DOT_FIELDS)), np.float32)
    cnt_b = np.zeros((H, W), np.float32)
    fb = Db[Db[:, 9] == KIND_FRECKLE]
    np.add.at(cnt_b, (np.clip(fb[:, 1].astype(int), 0, H - 1), np.clip(fb[:, 0].astype(int), 0, W - 1)), 1)
    vis = freckle_visible(masks)
    key, names = zone_keys(view, dd, masks)
    wmax = dominant_weight(view, dd)
    far_hair = edt(masks["hair_real"] & masks["fg"]) >= V15["hair_fade_px"]
    zt = {}
    L = V15["L"]
    for k, nm in enumerate(names):
        m = (key == k) & vis
        a = int(m.sum())
        if a < 2500:
            continue
        xv = m & (dd["g_tee"] >= 0.95) & (dd["g_den"] >= 0.95) & far_hair
        pure = xv & (wmax >= 0.6) & (masks["sil_dist"] >= 25)
        zt[nm] = dict(area_px=a, map_mean=round(float(dens[m].mean()), 2),
                      pure_px=int(pure.sum()),
                      pure_smooth_mean=round(float(dsm[pure].mean()), 2) if pure.sum() >= 600 else None,
                      pure_map_mean=round(float(dens[pure].mean()), 2) if pure.sum() >= 600 else None,
                      xview_map_mean=round(float(dens[xv].mean()), 2) if xv.sum() >= 2000 else None,
                      map_smooth_mean=round(float(dsm[m].mean()), 2),
                      factor_xL=round(float(dsm[m].mean()) / L, 3),
                      patch_share=round(float(dd["patch_share"][m].mean()), 3),
                      drawn_per50=round(float(cnt_b[m].sum()) / a * WIN_AREA, 2))
    st = dict(view=view["name"], tool_version=TOOL_VERSION, L=L, butt_peak=V15["butt_peak"],
              n_dots=int((D[:, 9] == KIND_FRECKLE).sum()), drawn_bare=int((Db[:, 9] == KIND_FRECKLE).sum()),
              drawn_clothed=int((Dc[:, 9] == KIND_FRECKLE).sum()), spots=res.get("spots", []),
              tidy=res.get("tidy"), zones=zt, levels={ZONE_NAMES[k]: v for k, v in masks["levels"].items()},
              thresholds={ZONE_NAMES[k]: v for k, v in masks["thr"].items()})
    regs = named_regions(view, res)
    nr = {}
    for nm, m in regs.items():
        a = int(m.sum())
        if a < 1500:
            continue
        e = dict(area_px=a, map_mean=round(float(dens[m].mean()), 2), map_smooth_mean=round(float(dsm[m].mean()), 2),
                 drawn_per50=round(float(cnt_b[m].sum()) / a * WIN_AREA, 2))
        if detect:
            for img_name, before, after, vm in (("bare", res["clean_bare"], res["bare"], masks["vis_bare"]),
                                                ("clothed", res["clean_clothed"], res["clothed"], masks["vis_clothed"])):
                mm = m & vm
                if mm.sum() < 1500:
                    continue
                xy, det = _det_xy(before, after, mm)
                wd = window_density(xy, mm)
                con = [d["contrast"] for d in det]
                e["visible_1x_" + img_name] = dict(
                    detected=len(det), mean_per50=round(len(det) / mm.sum() * WIN_AREA, 2),
                    win_max=round(wd["max"], 1), win_p90=round(wd["p90"], 1),
                    d_median=round(float(np.median([d["d"] for d in det])), 2) if det else None,
                    contrast_median=round(float(np.median(con)), 1) if con else None)
        nr[nm] = e
    st["regions"] = nr
    return st


# ----------------------------------------------------------------------------------------------
# acceptance (README "Acceptance checks")
# ----------------------------------------------------------------------------------------------
ACCEPT15 = dict(
    patch_core_map=(72.0, 92.0),          # L6: the crescent's calibrated map density (78-85 target)
    patch_core_visible=(15.0, 45.0),      # visible / 50x50 on the tanned lower buttock (comic tan 15-25, max ~40)
    patch_mid_thigh_over_scatter=(0.75, 1.45),  # by mid-thigh the patch has faded to the scatter level
    scatter_over_patch=(0.25, 0.42),      # densest scatter zone / patch core (L6: about 1/3)
    tee_max_xL=0.4 * 1.35,                # under the tee, beyond the ramp: <= 0.4 L (+ noise)
    ramp_half=(0.30, 0.70),               # map at W/2 into the tan / map beyond the ramp (g = 0.5)
    ramp_line_max=0.22,                   # map within 2 px of the line / beyond the ramp (g = 0.10)
    tee_floor=(0.65, 1.45),               # under the tee beyond the ramp: map / under-tee value (not 0)
    band_ratio=(0.8, 1.25),               # no band / step parallel to any line except the one ramp
    stencil_max=0.75,
    hugging_max=1.8,
    dot_d_median=(1.6, 2.8),
    inhom_nn=(0.70, 1.15),
    hem_band_min=0.75,
    order_tol=0.05,
    cross_view=(0.75, 1.33),
)
ZONE_ORDER = [  # L6: forearms ~ fronts of the thighs > upper arms below the sleeve > shins > lower back > flanks > midriff
    ("forearm", ("P", "Lat")), ("thigh", ("A",)), ("upperarm", ("P", "Lat")), ("shank", ("A",)),
    ("torso_mid", ("P",)), ("torso_mid", ("Lat",)), ("torso_mid", ("A",))]


def _band_ratio(dens, dist, region, a0, a1, b0, b1):
    a = region & (dist >= a0) & (dist < a1)
    b = region & (dist >= b0) & (dist < b1)
    if a.sum() < 400 or b.sum() < 400:
        return None
    mb = float(dens[b].mean())
    return float(dens[a].mean()) / mb if mb > 0.5 else None


def _stencil_window(density, dist, region, lo, hi):
    ds = cv2.GaussianBlur(density.astype(np.float32), (0, 0), 3)
    gx, gy = cv2.Sobel(ds, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(ds, cv2.CV_32F, 0, 1, ksize=5)
    dd_ = dist.astype(np.float32)
    hx, hy = cv2.Sobel(dd_, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(dd_, cv2.CV_32F, 0, 1, ksize=5)
    sel = region & (dist > lo) & (dist < hi) & cv2.erode(region.astype(np.uint8), disk(3)).astype(bool)
    gm, hm = np.sqrt(gx ** 2 + gy ** 2), np.sqrt(hx ** 2 + hy ** 2)
    ok = sel & (gm > 1e-4) & (hm > 1e-4)
    if ok.sum() < 200:
        return None
    cos = np.abs(gx * hx + gy * hy)[ok] / (gm[ok] * hm[ok])
    return float((cos * gm[ok]).sum() / gm[ok].sum())


def acceptance15(view, res, st=None):
    """All v15 checks for one applied view. Returns a list of dict(name, value, limit, ok)."""
    A = ACCEPT15
    P = V15
    masks, dd = res["masks"], res["dd"]
    D = as_dots(res["dots"])
    H, W = masks["zone"].shape
    dens, dsm = dd["dens"], dd["dens_smooth"]
    z = masks["zone"]
    vis = freckle_visible(masks)
    L = P["L"]
    st = st or stats15(view, res)
    out = []

    def chk(name, value, limit, ok, note=None):
        d = dict(name=name, value=value, limit=limit, ok=bool(ok))
        if note:
            d["note"] = note
        out.append(d)

    def rng_ok(v, r):
        return v is not None and r[0] <= v <= r[1]
    kb, kc = res["kept_bare"], res["kept_clothed"]
    Db = D[kb] if len(kb) else np.zeros((0, len(DOT_FIELDS)), np.float32)
    Dc = D[kc] if len(kc) else np.zeros((0, len(DOT_FIELDS)), np.float32)
    fb = Db[Db[:, 9] == KIND_FRECKLE]
    fxi = np.clip(fb[:, 0].astype(int), 0, W - 1)
    fyi = np.clip(fb[:, 1].astype(int), 0, H - 1)
    regs = st["regions"]
    # --- L6 butt patch
    core = regs.get("patch_core")
    has_patch = bool(view.get("patch_zone"))
    if has_patch:
        chk("patch_core_map", core["map_mean"] if core else None, A["patch_core_map"],
            core is not None and rng_ok(core["map_mean"], A["patch_core_map"]))
        for img in ("bare", "clothed"):
            v = core.get("visible_1x_" + img, {}).get("mean_per50") if core else None
            if v is not None:
                chk("patch_core_visible_" + img, v, A["patch_core_visible"], rng_ok(v, A["patch_core_visible"]))
        mid = regs.get("thigh_back_mid")
        if mid:
            m = named_regions(view, res)["thigh_back_mid"]
            sc = float(dd["scatter"][m].mean())
            r = float(dsm[m].mean()) / sc if sc > 0 else None
            chk("patch_mid_thigh_over_scatter", r, A["patch_mid_thigh_over_scatter"],
                rng_ok(r, A["patch_mid_thigh_over_scatter"]))
    # --- scatter level vs the patch (L6: densest scatter zone ~ 1/3 of the butt peak)
    zt = st["zones"]
    scat = {k: v for k, v in zt.items() if k.endswith("/tan") and v["patch_share"] < 0.1 and v["area_px"] >= 5000}
    if scat:
        kmax = max(scat, key=lambda k: scat[k]["map_mean"])
        ref = core["map_mean"] if (core and has_patch) else P["patch_target"]
        r = scat[kmax]["map_mean"] / ref
        chk("scatter_over_patch", round(r, 3), A["scatter_over_patch"], rng_ok(r, A["scatter_over_patch"]),
            "densest scatter zone %s" % kmax)
    # --- zone order on the noise-free map (L6)
    vals = []
    for seg, bks in ZONE_ORDER:
        best = None
        for b in bks:
            k = "%s/%s/tan" % (seg, b)
            if k in zt and zt[k]["patch_share"] < 0.1 and zt[k]["pure_smooth_mean"] is not None:
                v = zt[k]["pure_smooth_mean"]
                best = v if best is None else max(best, v)
        if best is not None:
            vals.append(("%s/%s" % (seg, "+".join(bks)), best))
    bad = [(a, b) for (a, va), (b, vb) in zip(vals[:-1], vals[1:]) if va < vb * (1 - A["order_tol"])]
    chk("zone_order", [[a, round(v, 1)] for a, v in vals], "non-increasing (5 % tolerance)", not bad,
        "out of order: %s" % bad if bad else None)
    # --- under the tee: light, and the ramp goes down to the under-tee value, not to 0
    tee = (z == Z_TEE) & vis
    dt = dd["d_tee"]
    Wt = dd["W_tee"]
    deep = tee & (dt < -Wt)
    if deep.sum() > 2000:
        v = float(dens[deep].mean()) / L
        chk("tee_level_xL", round(v, 3), A["tee_max_xL"], v <= A["tee_max_xL"])
        fe = float(dd["F_tee"][deep].mean())
        r = float(dsm[deep].mean()) / fe if fe > 0 else None
        chk("tee_ramp_floor", r, A["tee_floor"], rng_ok(r, A["tee_floor"]))
    # --- the one ramp: shape at the shorts lines (crisp) and the tee lines (soft); no trough, no step
    tanv = (z == Z_TAN) & vis & (masks["sil_dist"] > 25) & (dd["patch_share"] < 0.5)
    for nm, dline, Wd in (("denim", dd["d_den"], P["W_denim"]), ("tee", dd["d_tee"], None)):
        if Wd is None:
            Wv = np.median(Wt[(np.abs(dline) < 3) & tanv]) if ((np.abs(dline) < 3) & tanv).sum() > 50 else P["W_sleeve"]
        else:
            Wv = Wd
        ref = tanv & (dline >= Wv) & (dline < Wv + 30)
        if ref.sum() < 800:
            continue
        # normalise each pixel by its own unramped value so zone factors do not blur the shape
        if nm == "denim":
            base = np.where(dd["g_den"] > 1e-3, dsm / np.maximum(dd["g_den"], 1e-3), 0)
        else:
            base = dd["F_tan"] * np.where(dd["g_den"] > 0, dd["g_den"], 0)
        half = tanv & (np.abs(dline - Wv / 2) < 2)
        at0 = tanv & (dline >= 0) & (dline < 2)
        rh = float(dsm[half].sum() / max(base[half].sum(), 1e-6)) if half.sum() > 100 else None
        r0 = float(dsm[at0].sum() / max(base[at0].sum(), 1e-6)) if at0.sum() > 100 else None
        if nm == "tee" and rh is not None:
            # TAN -> under-tee value: (D - Fe) / (Ft - Fe) is the ramp g
            fe = dd["F_tee"]
            ft = dd["F_tan"] * dd["g_den"]
            num = (dsm - fe * dd["g_den"])[half].sum()
            den_ = (ft - fe * dd["g_den"])[half].sum()
            rh = float(num / den_) if den_ > 0 else None
            num0 = (dsm - fe * dd["g_den"])[at0].sum()
            den0 = (ft - fe * dd["g_den"])[at0].sum()
            r0 = float(num0 / den0) if (at0.sum() > 100 and den0 > 0) else None
        if rh is not None:
            chk("ramp_half_%s" % nm, round(rh, 3), A["ramp_half"], rng_ok(rh, A["ramp_half"]), "W = %.0f px" % Wv)
        if r0 is not None:
            chk("ramp_at_line_%s" % nm, round(r0, 3), A["ramp_line_max"], r0 <= A["ramp_line_max"])
        # beyond the ramp: no further step or band along the line
        br = _band_ratio(dsm, dline, tanv, Wv, Wv + 12, Wv + 12, Wv + 30)
        if br is not None:
            chk("beyond_ramp_band_%s" % nm, round(br, 3), A["band_ratio"], rng_ok(br, A["band_ratio"]))
        Wp = Wt if Wd is None else np.full((H, W), float(Wd), np.float32)
        sf = _stencil_window(dens, dline - 1.25 * Wp, tanv, 0, 30)
        if sf is not None:
            chk("beyond_ramp_stencil_%s" % nm, round(sf, 3), A["stencil_max"], sf <= A["stencil_max"])
    # --- no step / band along internal ink lines (same zone both sides; not the fold crease)
    fold_near = edt(dd["fold"]) < 14 if dd["fold"].any() else np.zeros((H, W), bool)
    edges = edt(masks["tan_step"] | masks["hem"] | (z == Z_DENIM) | (z == Z_OTHER)) < 30
    ink_int = masks["ink_hard"] & (masks["sil_dist"] > 30) & ~fold_near & ~edges
    ink_int &= cv2.dilate(vis.astype(np.uint8), disk(3)).astype(bool)
    if ink_int.sum() > 200:
        di = edt(ink_int)
        reg = vis & ~edges & ~fold_near & (masks["sil_dist"] > 25)
        br = _band_ratio(dsm, di, reg, 0, 12, 12, 30)
        chk("ink_band_ratio", round(br, 3) if br else None, A["band_ratio"], br is None or rng_ok(br, A["band_ratio"]))
        # drawn dots: no hugging of the ink lines (vs what the map expects in each band)
        dfb = di[fyi, fxi]
        e_near = float(dens[reg & (di < 6)].sum()) / WIN_AREA
        e_mid = float(dens[reg & (di >= 6) & (di < 24)].sum()) / WIN_AREA
        inr = reg[fyi, fxi]
        n_near, n_mid = float(((dfb < 6) & inr).sum()), float(((dfb >= 6) & (dfb < 24) & inr).sum())
        if e_near >= 15 and e_mid >= 15 and n_mid >= 5:
            hr = (n_near / e_near) / (n_mid / e_mid)
            chk("ink_hugging", round(hr, 3), A["hugging_max"], hr <= A["hugging_max"])
    # --- rows and clumps on lines (drawn dots, both images)
    lines = masks["hem"] | masks["tan_step"]
    ldist = edt(lines | masks["ink"])
    for img, DD in (("bare", fb), ("clothed", Dc[Dc[:, 9] == KIND_FRECKLE])):
        xy = DD[:, :2].astype(np.float64)
        da = dens[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)] if len(xy) else np.zeros(0)
        nr = len(find_rows(xy, lines, dens))
        nc = len(find_line_clusters(xy, ldist, da))
        chk("rows_%s" % img, nr, 0, nr == 0)
        chk("line_clumps_%s" % img, nc, 0, nc == 0)
    # --- zero zones: the layer is exactly 0 there (spots only on covered skin, at their own footprints)
    layer = res["layer"]
    lay = np.abs(layer).max(-1) > 0
    allowed_f = (z == Z_TAN) | (z == Z_TEE)
    spot_foot = np.zeros((H, W), bool)
    for row in D[D[:, 9] != KIND_FRECKLE]:
        m, x0, y0, foot = dot_footprint(row)
        h_, w_ = foot.shape
        ya, yb, xa, xb = max(y0, 0), min(y0 + h_, H), max(x0, 0), min(x0 + w_, W)
        spot_foot[ya:yb, xa:xb] |= (m > 0.0)[ya - y0:yb - y0, xa - x0:xb - x0]
    spot_foot = cv2.dilate(spot_foot.astype(np.uint8), disk(3)).astype(bool)
    on_zero = lay & ~allowed_f & ~((z == Z_DENIM) & spot_foot)
    chk("layer_zero_on_zero_zones_px", int(on_zero.sum()), 0, on_zero.sum() == 0)
    nod = masks["nodot"] | masks["hair"] | (z == Z_OTHER) | ~masks["skin_b"]
    chk("layer_zero_on_nodot_hair_other_px", int((lay & nod).sum()), 0, (lay & nod).sum() == 0)
    # freckles (kind 0) on covered skin: none
    fz = z[fyi, fxi]
    chk("freckles_on_denim", int((fz == Z_DENIM).sum()), 0, (fz == Z_DENIM).sum() == 0)
    # --- pixels: changed only on the supports; head byte-identical; identical before -> identical after
    for img, before, after, vm in (("bare", res["clean_bare"], res["bare"], masks["vis_bare"]),
                                   ("clothed", res["clean_clothed"], res["clothed"], masks["vis_clothed"])):
        ch = np.any(before != after, -1)
        outside = ch & ~(vm & (allowed_f | ((z == Z_DENIM) & spot_foot)))
        chk("changed_outside_support_%s_px" % img, int(outside.sum()), 0, outside.sum() == 0)
        head = polys_mask((H, W), view.get("nodot", {}).get("head", []))
        chk("head_identical_%s" % img, int((ch & head).sum()), 0, (ch & head).sum() == 0)
    same0 = masks["same0"]
    diff = np.any(res["clothed"][same0] != res["bare"][same0], -1)
    chk("identical_in_identical_out_px", int(diff.sum()), 0, diff.sum() == 0)
    # one layer in both images: each output = its input x exp(the bare image's layer), exactly
    for img, before, after, vm in (("bare", res["clean_bare"], res["bare"], masks["vis_bare"]),
                                   ("clothed", res["clean_clothed"], res["clothed"], masks["vis_clothed"])):
        pred = apply_layer(before, layer, vm)
        dev = int(np.abs(pred.astype(int) - after.astype(int)).max())
        chk("one_layer_%s_max_level" % img, dev, 0, dev == 0)
    vc = masks["vis_clothed"]
    ch_c = np.any(res["clothed"] != res["clean_clothed"], -1)
    ch_b = np.any(res["bare"] != res["clean_bare"], -1)
    dis = int((vc & masks["same0"] & (ch_c != ch_b)).sum())
    chk("clothed_bare_agree_px", dis, 0, dis == 0)
    # --- fold crease, crotch end, specks
    if dd["fold"].any():
        dfold = edt(dd["fold"])[fyi, fxi]
        chk("fold_within3", int((dfold <= P["fold_zero_px"]).sum()), 0, (dfold <= P["fold_zero_px"]).sum() == 0)
        near10 = int((dfold <= P["fold_half_px"]).sum())
        a10 = float(dens[vis & (edt(dd["fold"]) <= P["fold_half_px"])].sum()) / WIN_AREA
        chk("fold_within10_vs_map", [near10, round(a10, 1)], "<= map + 3 sqrt(map) + 2",
            near10 <= a10 + 3 * math.sqrt(max(a10, 0)) + 2)
    ce = view.get("crotch_end", [])
    if ce:
        n_ce = sum(int((np.hypot(fb[:, 0] - cx, fb[:, 1] - cy) <= P["crotch_zero_px"]).sum()) for cx, cy in ce)
        chk("crotch_end_empty", n_ce, 0, n_ce == 0)
    for img in ("bare", "clothed"):
        alpha_key = "alpha_" + img
        lm = layer if img == "bare" else layer * masks["vis_clothed"][..., None]
        n_sp = isolated_specks(lm)
        chk("isolated_specks_%s" % img, n_sp, 0, n_sp == 0)
    # --- dots look like the v14b calibration (visible size), field is random-to-clumped, no hem strip
    if core and "visible_1x_bare" in core and core["visible_1x_bare"]["d_median"]:
        v = core["visible_1x_bare"]["d_median"]
        chk("dot_d_median", v, A["dot_d_median"], rng_ok(v, A["dot_d_median"]))
    if has_patch:
        cm = named_regions(view, res).get("patch_core")
        if cm is not None and cm.sum() > 3000:
            sel = cm[fyi, fxi]
            nn = inhom_nn_index(fb[sel, :2], dens, cm, seed=int(view.get("seed", 0)))
            if nn is not None:
                chk("patch_inhom_nn", round(nn, 3), A["inhom_nn"], rng_ok(nn, A["inhom_nn"]))
    occ = masks["occ_clothed"]
    if occ.any():
        from scipy import ndimage as ndi
        docc, (iy, ix) = ndi.distance_transform_edt(~occ, return_indices=True)
        lab = dd["parts"]["label"]
        real_hem = lab == lab[iy, ix]          # a garment edge ON this part (not a limb in front of it)
        docc = np.where(real_hem, docc, 1e6)
        # expected counts only where a dot can be drawn at all (>= 3 px from a tan line, ink or outline:
        # render_layer drops dots whole within clear_px of them), so the keep-out is not read as a strip
        vcf = vc & allowed_f & (edt(~vis) >= CAL["clear_px"] + 1.0)
        fc = Dc[Dc[:, 9] == KIND_FRECKLE]
        dd_ = docc[np.clip(fc[:, 1].astype(int), 0, H - 1), np.clip(fc[:, 0].astype(int), 0, W - 1)]
        a_near = float(dens[vcf & (docc < 6)].sum()) / WIN_AREA
        a_mid = float(dens[vcf & (docc >= 6) & (docc < 20)].sum()) / WIN_AREA
        n_near, n_mid = float((dd_ < 6).sum()), float(((dd_ >= 6) & (dd_ < 20)).sum())
        if a_near >= 15 and a_mid >= 15 and n_mid >= 5:
            hb = (n_near / a_near) / (n_mid / a_mid)
            # one draw has only ~15-25 dots in the 6 px band, so the ratio alone is mostly Poisson noise
            # (sd ~0.25): fail when the band is SIGNIFICANTLY below hem_band_min of the level 6-20 px out
            # (one-sided Poisson test at 5 %), i.e. a real strip, not an unlucky draw
            from scipy.stats import poisson
            e_near = a_near * n_mid / a_mid
            n_min = int(poisson.ppf(0.05, A["hem_band_min"] * e_near))
            chk("clothed_hem_band", [round(hb, 3), int(n_near), round(e_near, 1)],
                ">= %.2f, or n_near >= Poisson 5%% quantile of %.2f x expected (%d)" % (A["hem_band_min"],
                                                                                    A["hem_band_min"], n_min),
                hb >= A["hem_band_min"] or n_near >= n_min)
    # --- covered-skin spots: only spots there; per cheek 1-2 spots + 0-1 mole where the site shows
    placed = [s for s in res.get("spots", []) if s.get("placed")]
    by = {}
    for s in placed:
        by.setdefault(s["site"], []).append(s["kind"])
    for site, ks in by.items():
        ns, nm = ks.count(KIND_SPOT), ks.count(KIND_MOLE)
        lim = (2, 1) if site.startswith("cheek") else (1, 1)
        chk("spots_%s" % site, [ns, nm], "spots <= %d, moles <= %d" % lim, ns <= lim[0] and nm <= lim[1])
    return out


def unrender(img, logm, mask=None):
    """Remove a layer that apply_layer() put in (exact up to rounding: +-1 level)."""
    lm = logm if mask is None else logm * mask[..., None].astype(np.float32)
    out = img[..., :3].astype(np.float32) * np.exp(-lm)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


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


def isolated_specks(logm, mask=None, min_drop=0.025, frac=0.25):
    """Count changed pixels darker than `min_drop` (fraction) whose 8 neighbours are all under `frac` of
    their darkening: a dot that renders as a single hard pixel."""
    dr = 1.0 - np.exp(logm.mean(-1))
    if mask is not None:
        dr = np.where(mask, dr, 0)
    nb = cv2.dilate(dr, np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], np.uint8))
    return int(((dr > min_drop) & (nb < frac * dr)).sum())


# ----------------------------------------------------------------------------------------------
# cross-view checks
# ----------------------------------------------------------------------------------------------
def crossview(stats_by_view, maps=None):
    """Front/back vs the profiles: the same (segment, direction, exposure) zone must carry the same map
    density in every view that shows it (0.75-1.33). herright's map must be her-left's mirrored."""
    out = []
    keys = {}
    for v, st in stats_by_view.items():
        for k, z in st["zones"].items():
            # the same skin in each view: the zone's pixels outside the tan-line ramps and the hair-tip
            # fade (stats15 'xview'), so a zone a view only shows next to a ramp is not compared
            if z.get("xview_map_mean") is not None and z["patch_share"] < 0.1:
                keys.setdefault(k, {})[v] = z["xview_map_mean"]
    lo, hi = ACCEPT15["cross_view"]
    for k, d in sorted(keys.items()):
        if len(d) < 2:
            continue
        vs = sorted(d)
        for i in range(len(vs)):
            for j in range(i + 1, len(vs)):
                a, b = d[vs[i]], d[vs[j]]
                if min(a, b) < 3:          # too light to compare (sparse under-tee zones)
                    continue
                r = a / b
                out.append(dict(name="cross_%s_%s_vs_%s" % (k, vs[i], vs[j]), value=round(r, 3),
                                limit=[lo, hi], ok=bool(lo <= r <= hi)))
    if maps and "herleft" in maps and "herright" in maps:
        a = maps["herleft"][:, ::-1]
        b = maps["herright"]
        m = (a > 0.5) & (b > 0.5)
        if m.sum() > 1000:
            r = float(np.median(b[m] / a[m]))
            c = float(np.corrcoef(a[m], b[m])[0, 1])
            out.append(dict(name="herright_vs_mirrored_herleft_median_ratio", value=round(r, 3), limit=[0.9, 1.1],
                            ok=bool(0.9 <= r <= 1.1)))
            out.append(dict(name="herright_vs_mirrored_herleft_corr", value=round(c, 3), limit=0.9, ok=bool(c >= 0.9)))
    return out


# ----------------------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------------------
def _cli(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Taylor freckles v15 (DECISIONS L1, L2, L5, L6; RULES_J J4).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("apply", help="apply a view's v15 field to its clothed + bare images (one layer)")
    a.add_argument("--view", required=True, help="front|herleft|herright|back or a view json path")
    a.add_argument("--clothed", required=True, help="clothed image WITHOUT body freckles")
    a.add_argument("--bare", required=True, help="bare image WITHOUT body freckles")
    a.add_argument("--out-clothed", required=True)
    a.add_argument("--out-bare", required=True)
    a.add_argument("--stats", default=None, help="write stats + acceptance json here")
    a.add_argument("--dots", default=None, help="write the dot field json here")
    a.add_argument("--dots-in", default=None, help="reuse a saved dot field instead of sampling")
    a.add_argument("--layer", default=None, help="write the layer (.npz) here, for `unrender`")
    a.add_argument("--map", default=None, help="write the density map (.npy, dots per 50x50) here")
    a.add_argument("--seed-offset", type=int, default=0, help="another draw of the same map")
    a.add_argument("--no-detect", action="store_true", help="skip the 1x detector measurements (faster)")
    m = sub.add_parser("maps", help="write the density map and zone/part overlays of a view")
    m.add_argument("--view", required=True)
    m.add_argument("--clothed", required=True)
    m.add_argument("--bare", required=True)
    m.add_argument("--out", required=True, help="output folder")
    c = sub.add_parser("crossview", help="cross-view checks from `apply --stats` files (and `--map` files)")
    c.add_argument("--stats", nargs="+", required=True)
    c.add_argument("--maps", nargs="*", default=[], help="view=path.npy pairs (herleft, herright)")
    u = sub.add_parser("unrender", help="remove a v15 layer from an output image (exact to +-1)")
    u.add_argument("--img", required=True)
    u.add_argument("--layer", required=True)
    u.add_argument("--which", choices=["bare", "clothed"], required=True)
    u.add_argument("--out", required=True)
    e = sub.add_parser("erase", help="erase dots inside a polygon (old body freckles; not on v15 output)")
    e.add_argument("--img", required=True)
    e.add_argument("--poly", required=True, help="json list of [x,y]")
    e.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "erase":
        img = load_rgb(args.img)
        clean, rem = erase_dots(img, poly_mask(img.shape, json.loads(args.poly)))
        save_rgb(clean, args.out)
        print("removed px", int(rem.sum()))
        return 0
    if args.cmd == "unrender":
        img = load_rgb(args.img)
        z = np.load(args.layer)
        layer = load_layer(args.layer)
        key = "vis_" + args.which
        mask = None
        if key in z.files:
            mask = np.zeros(layer.shape[:2], bool)
            y0, y1, x0, x1 = z["box"]
            mask[y0:y1, x0:x1] = z[key]
        save_rgb(unrender(img, layer, mask), args.out)
        return 0
    if args.cmd == "crossview":
        sts = {}
        for p in args.stats:
            with open(p) as f:
                s = json.load(f)
            sts[s["view"]] = s
        maps = {}
        for kv in args.maps:
            k, v = kv.split("=", 1)
            maps[k] = np.load(v)
        res = crossview(sts, maps)
        bad = [r for r in res if not r["ok"]]
        print(json.dumps(res, indent=1))
        print("crossview: %d checks, %d failed" % (len(res), len(bad)))
        return 1 if bad else 0
    view = load_view(args.view)
    cin, bin_ = load_rgb(args.clothed)[..., :3], load_rgb(args.bare)[..., :3]
    if args.cmd == "maps":
        os.makedirs(args.out, exist_ok=True)
        masks = view_masks15(cin, bin_, view)
        dd = density15(view, masks)
        np.save(os.path.join(args.out, view["name"] + "_map.npy"), dd["dens"].astype(np.float32))
        save_density(dd["dens"], os.path.join(args.out, view["name"] + "_map.png"))
        print(view["name"], "map max %.1f" % dd["dens"].max(), "expected dots %.0f" % (dd["dens"].sum() / WIN_AREA))
        return 0
    dots_in = None
    if args.dots_in:
        with open(args.dots_in) as f:
            dots_in = dots_from_json(json.load(f))
    res = apply_view15(view, cin, bin_, dots=dots_in, seed_offset=args.seed_offset)
    st = stats15(view, res, detect=not args.no_detect)
    acc = acceptance15(view, res, st)
    st["acceptance"] = acc
    bad = [c for c in acc if not c["ok"]]
    print("%s: %d dots, drawn bare %d / clothed %d; acceptance: %d checks, %d failed" %
          (view["name"], st["n_dots"], st["drawn_bare"], st["drawn_clothed"], len(acc), len(bad)))
    for c in bad:
        print("  FAIL", c)
    save_rgb(res["clothed"], args.out_clothed)
    save_rgb(res["bare"], args.out_bare)
    if args.layer:
        save_layer(args.layer, res["layer"], res["masks"])
    if args.map:
        np.save(args.map, res["dens"].astype(np.float32))
    if args.stats:
        with open(args.stats, "w") as f:
            json.dump(st, f, indent=1, default=float)
    if args.dots:
        with open(args.dots, "w") as f:
            json.dump(dots_to_json(res["dots"]), f)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(_cli())
