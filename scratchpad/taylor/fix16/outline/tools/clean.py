#!/usr/bin/env python3
"""clean.py: local smudge / speck / blotch removal that extends the surrounding original colours and shading.

  python3 clean.py --base IMG --out DIR --name NAME (--box X0 Y0 X1 Y1 | --poly "x,y;..." | --region-mask M.png)
                   [--mode auto|skin|bg] [--defect-mask D.png | --defect-poly "x,y;..."] [--thresh 3.5] [--min-area 3]
                   [--max-area 6000] [--protect P.png ...] [--keep-poly "x,y;..."] [--split auto|none]
                   [--fix auto|chroma|fill] [--dilate 1] [--accumulate PREV_change.png] [--dry]

Only pixels inside the region are ever changed. Without an explicit defect mask the defects are found
automatically: pixels whose colour departs from a robust (median, step-preserving) local reference by more
than --thresh (CIELAB dE), turning GREYER / BLUER / PURPLER than the skin around them, or lighter specks,
in components between --min-area and --max-area px. The reference is a robust 2nd-order surface fitted per
tone (tan / pale) over the region, so draw the box around the smudge with some clean skin around it. Real features are excluded and never touched:
  - ink and definition lines (dark, elongated), the outline and its rim band
  - freckles and strokes (darker than the fitted skin surface with the skin's hue)
  - tan lines (the region is split into two tones; the transition pixels are a feature; fills are per tone)
  - anything in --protect masks or --keep-poly polygons (band-aid, piercings, tuft, logo, stitching ...)
Fix (--fix auto picks): 'chroma' keeps each pixel's own lightness (form shading, grain) and replaces only its
colour by the fitted skin colour, feathered (colour bleeds, purple-grey smears); 'fill' = membrane (Laplace) interpolation from the same-tone pixels around each hole (keeps the shading
gradient, no blur halo), split along a tan line when the ring around the hole has two tones; plus the
fine grain of a nearby clean patch. --mode bg: specks in the background are replaced by the background
gradient model (+ the base's own grain).
Outputs: NAME_result.png, NAME_change.png, NAME_defects.png (what was found), NAME_ba3x.png.
"""
import argparse
import os
import sys

import cv2
import numpy as np
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.linalg import spsolve

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (background_model, bg_fill, chroma, crop_up, ink_masks, is_bandlike, labelled_row, load_mask, load_rgb,
                    luma, parse_points, poly_mask, save_mask, save_rgb, to_u8)


def to_lab(img):
    return cv2.cvtColor(to_u8(img), cv2.COLOR_RGB2LAB).astype(np.float32) * np.array([100 / 255.0, 1, 1], np.float32) - np.array([0, 128, 128], np.float32)


def membrane_fill(img, hole, known):
    """Laplace interpolation of img over 'hole' using Dirichlet values on 'known' 4-neighbours (others: zero flux)."""
    ys, xs = np.nonzero(hole)
    n = len(ys)
    if n == 0:
        return img
    index = -np.ones(hole.shape, np.int64)
    index[ys, xs] = np.arange(n)
    rows, cols, vals = [], [], []
    rhs = np.zeros((n, img.shape[2]))
    diag = np.zeros(n)
    H, W = hole.shape
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < H) & (nx >= 0) & (nx < W)
        nyc, nxc = np.clip(ny, 0, H - 1), np.clip(nx, 0, W - 1)
        inU = ok & hole[nyc, nxc]
        inD = ok & ~hole[nyc, nxc] & known[nyc, nxc]
        diag += inU | inD
        r = np.nonzero(inU)[0]
        rows += r.tolist()
        cols += index[nyc[r], nxc[r]].tolist()
        vals += [-1.0] * len(r)
        d = np.nonzero(inD)[0]
        rhs[d] += img[nyc[d], nxc[d]]
    diag = np.maximum(diag, 1e-6)
    A = sparse.csr_matrix((vals + diag.tolist(), (rows + list(range(n)), cols + list(range(n)))), shape=(n, n))
    out = img.copy()
    sol = np.column_stack([spsolve(A.tocsc(), rhs[:, c]) for c in range(img.shape[2])])
    out[ys, xs] = sol
    return out


def grain_transfer(img, hole, clean, sigma=1.2):
    """Copy the fine grain (high-pass) from the nearest fully clean shifted patch."""
    hp = img - np.stack([ndi.gaussian_filter(img[..., c], sigma) for c in range(3)], -1)
    ys, xs = np.nonzero(hole)
    if len(ys) == 0:
        return np.zeros_like(img)
    hgt = ys.max() - ys.min() + 3
    wid = xs.max() - xs.min() + 3
    H, W = hole.shape
    best = None
    for k in (1, 2, 3):
        for dy, dx in ((0, wid), (0, -wid), (hgt, 0), (-hgt, 0), (hgt, wid), (-hgt, -wid), (hgt, -wid), (-hgt, wid)):
            sy, sx = ys + dy * k, xs + dx * k
            if sy.min() < 0 or sx.min() < 0 or sy.max() >= H or sx.max() >= W:
                continue
            if clean[sy, sx].all():
                best = (dy * k, dx * k)
                break
        if best:
            break
    out = np.zeros_like(img)
    if best:
        out[ys, xs] = hp[ys + best[0], xs + best[1]]
    return out


def _poly_design(xs, ys, cx, cy, sc):
    u = (xs - cx) / sc
    v = (ys - cy) / sc
    return np.column_stack([np.ones_like(u), u, v, u * u, u * v, v * v])


def tone_classes(lab, region, feat):
    """Split the region's skin into (up to) two tones (tan / pale) with k-means on Lab; -1 = feature/excluded."""
    cls = np.full(region.shape, -1, np.int8)
    use = region & ~feat
    v = (lab[use] * np.array([0.35, 1.0, 1.0], np.float32)).astype(np.float32)  # tone = colour, not shading
    if len(v) < 20:
        return cls, 1
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.1)
    _, lbl, cen = cv2.kmeans(v, 2, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    sep = np.linalg.norm(cen[0] - cen[1])
    frac = lbl.mean()
    if sep > 7 and 0.04 < frac < 0.96:
        cls[use] = lbl.ravel()
        # clean the partition (tan lines are smooth curves): majority filter
        for c in (0, 1):
            m = ndi.binary_opening(cls == c, iterations=1)
            cls[(cls == c) & ~m] = 1 - c
        return cls, 2
    cls[use] = 0
    return cls, 1


def fit_surfaces(lab, cls, ncls):
    """Robust 2nd-order polynomial surface of L, a, b per tone class (IRLS Huber). Returns fitted Lab image."""
    fit = np.zeros_like(lab)
    H, W = cls.shape
    yy, xx = np.mgrid[0:H, 0:W]
    for c in range(ncls):
        m = cls == c
        if m.sum() < 12:
            continue
        xs, ys = xx[m].astype(float), yy[m].astype(float)
        cx, cy, sc = xs.mean(), ys.mean(), max(H, W) / 2.0
        X = _poly_design(xs, ys, cx, cy, sc)
        Xall = _poly_design(xx.ravel().astype(float), yy.ravel().astype(float), cx, cy, sc)
        for ch in range(3):
            y = lab[..., ch][m]
            w = np.ones(len(y))
            for _ in range(6):
                sw = np.sqrt(w)
                coef, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
                r = y - X @ coef
                s = 1.4826 * np.median(np.abs(r)) + 1e-3
                w = np.where(np.abs(r) <= 1.5 * s, 1.0, 1.5 * s / np.abs(r))
            fit[..., ch] = np.where(cls == c, (Xall @ coef).reshape(H, W), fit[..., ch])
    return fit


def detect_defects(img, region, thresh, min_area, max_area, keep):
    """Smudges / blotches / colour bleeds: chromatic departures (greyer, bluer / purpler) from a robust smooth
    per-tone surface, and odd light or grey specks. Returns (defect mask, soft weight 0..1, fitted Lab, info)."""
    ys, xs = np.nonzero(region)
    ctx = 16  # fit the skin surface on a margin around the region (better at the region's border)
    y0, y1 = max(0, ys.min() - ctx), min(img.shape[0], ys.max() + 1 + ctx)
    x0, x1 = max(0, xs.min() - ctx), min(img.shape[1], xs.max() + 1 + ctx)
    sub = img[y0:y1, x0:x1]
    reg_in = region[y0:y1, x0:x1]
    reg = ndi.binary_dilation(reg_in, iterations=ctx)
    lab = to_lab(sub)
    core, ink, alpha = ink_masks(sub)
    L = lab[..., 0]
    lines = ndi.binary_dilation(ink, iterations=2)
    band = is_bandlike(sub) & ndi.binary_dilation(ink, iterations=14)
    feat = lines | band | keep[y0:y1, x0:x1]
    cls, ncls = tone_classes(lab, reg, feat)
    # tan-line transition pixels (mixed tones) are part of a real feature
    if ncls == 2:
        edge = ndi.binary_dilation(cls == 0, iterations=1) & ndi.binary_dilation(cls == 1, iterations=1)
        feat |= ndi.binary_dilation(edge, iterations=1)
    fit = fit_surfaces(lab, cls, ncls)
    dab = np.hypot(lab[..., 1] - fit[..., 1], lab[..., 2] - fit[..., 2])
    Cp = np.hypot(lab[..., 1], lab[..., 2])
    Cf = np.hypot(fit[..., 1], fit[..., 2])
    greyer = Cf - Cp
    bluer = fit[..., 2] - lab[..., 2]
    dL = L - fit[..., 0]
    score = np.maximum(greyer, bluer)
    score = ndi.gaussian_filter(np.where(feat | (cls < 0), 0, score), 0.8)
    darkdot = dL < -12  # freckles / strokes: darker with the skin's hue
    paler = dL > 8      # paler skin (untanned strip) is not a smudge
    cand = reg_in & ~feat & (cls >= 0) & (score > thresh * 0.6) & (dab > thresh * 0.6) & ~darkdot & ~paler
    speck = reg_in & ~feat & (cls >= 0) & (dL > 12) & (Cp < 0.5 * Cf) & (dab > 2 * thresh)
    cand |= speck
    lab_c, n = ndi.label(cand, structure=np.ones((3, 3)))
    defects = np.zeros_like(cand)
    info = dict(n_candidates=int(n), tones=int(ncls), defects=0, rejected_small=0, rejected_large=0)
    for i, sl in enumerate(ndi.find_objects(lab_c), start=1):
        comp = lab_c[sl] == i
        area = int(comp.sum())
        if area < min_area:
            info["rejected_small"] += 1
            continue
        if area > max_area:
            info["rejected_large"] += 1
            continue
        peak = score[sl][comp].max()
        if peak < thresh and not speck[sl][comp].any():
            continue
        if area > 40 and speck[sl][comp].mean() > 0.5:
            continue  # a big pale area is skin, not a speck
        defects[sl] |= comp
        info["defects"] += 1
    full = np.zeros(region.shape, bool)
    full[y0:y1, x0:x1] = defects
    wsoft = np.zeros(region.shape, np.float32)
    ws = np.clip((score - thresh * 0.4) / max(thresh * 0.8, 1e-3), 0, 1)
    ws = np.where(ndi.binary_dilation(defects, iterations=2), ws, 0)
    wsoft[y0:y1, x0:x1] = ndi.gaussian_filter(ws, 0.7)
    fitfull = np.zeros(img.shape, np.float32)
    fitfull[y0:y1, x0:x1] = fit
    info["dL_mean_in_defects"] = float(np.abs(dL[defects]).mean()) if defects.any() else 0.0
    return full, wsoft, fitfull, info


def chroma_correct(img, wsoft, fitlab, region):
    """Replace a*, b* by the fitted skin surface (keeps the pixel's own lightness = shading and grain)."""
    lab = to_lab(img)
    w = wsoft[..., None]
    new = lab.copy()
    new[..., 1:] = lab[..., 1:] * (1 - w[..., 0:1]) + fitlab[..., 1:] * w[..., 0:1]
    enc = (new + np.array([0, 128, 128], np.float32)) / np.array([100 / 255.0, 1, 1], np.float32)
    rgb = cv2.cvtColor(np.clip(np.rint(enc), 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    out = img.copy()
    m = (wsoft > 0.02) & region
    out[m] = rgb[m]
    return out


def fill_skin(img, holes, region, split="auto", protect_any=None):
    out = img.copy()
    lab = to_lab(img)
    lab_h, n = ndi.label(ndi.binary_dilation(holes, iterations=1) & region)
    core, ink, _ = ink_masks(img)
    for i, sl in enumerate(ndi.find_objects(lab_h), start=1):
        pad = 10
        y0, y1 = max(0, sl[0].start - pad), min(img.shape[0], sl[0].stop + pad)
        x0, x1 = max(0, sl[1].start - pad), min(img.shape[1], sl[1].stop + pad)
        hole = (lab_h[y0:y1, x0:x1] == i)
        ring = ndi.binary_dilation(hole, iterations=6) & ~hole & ~ink[y0:y1, x0:x1]
        if protect_any is not None:
            hole &= ~protect_any[y0:y1, x0:x1]
        if not hole.any() or ring.sum() < 4:
            continue
        sub = img[y0:y1, x0:x1].astype(np.float64)
        labs = lab[y0:y1, x0:x1]
        classes = np.zeros(hole.shape, np.int8)
        two = False
        if split == "auto" and ring.sum() >= 12:
            v = labs[ring].astype(np.float32)
            crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.1)
            _, lbl, cen = cv2.kmeans(v, 2, None, crit, 3, cv2.KMEANS_PP_CENTERS)
            sep = np.linalg.norm(cen[0] - cen[1])
            frac = lbl.mean()
            if sep > 7 and 0.15 < frac < 0.85:
                two = True
                cl = np.zeros(hole.shape, np.float32)
                cl[ring] = lbl.ravel()
                # class boundary through the hole: normalised convolution of the indicator, 4x supersampled
                ind = ndi.gaussian_filter(cl * ring, 2.5)
                den = ndi.gaussian_filter(ring.astype(np.float32), 2.5)
                p = np.where(den > 1e-4, ind / np.maximum(den, 1e-6), 0.5)
                up = cv2.resize(p, (p.shape[1] * 4, p.shape[0] * 4), interpolation=cv2.INTER_LINEAR)
                frac1 = cv2.resize((up > 0.5).astype(np.float32), (p.shape[1], p.shape[0]), interpolation=cv2.INTER_AREA)
                classes = (frac1 > 0.5).astype(np.int8)
                known_cls = np.full(hole.shape, -1, np.int8)
                known_cls[ring] = lbl.ravel()
        if two:
            fills = []
            for c in (0, 1):
                hc = hole.copy()  # fill the whole hole from class c only, blend by coverage
                kn = (known_cls == c)
                fills.append(membrane_fill(sub, hc, kn))
            f1 = frac1[..., None]
            filled = fills[0] * (1 - f1) + fills[1] * f1
        else:
            filled = membrane_fill(sub, hole, ring)
        clean = ~ndi.binary_dilation(hole, iterations=2) & ~ink[y0:y1, x0:x1]
        grain = grain_transfer(sub, hole, clean)
        res = filled + grain
        o = out[y0:y1, x0:x1]
        o[hole] = res[hole]
        out[y0:y1, x0:x1] = o
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="clean")
    ap.add_argument("--box", nargs=4, type=float)
    ap.add_argument("--poly")
    ap.add_argument("--region-mask")
    ap.add_argument("--mode", choices=["auto", "skin", "bg"], default="auto")
    ap.add_argument("--defect-mask")
    ap.add_argument("--defect-poly", action="append")
    ap.add_argument("--thresh", type=float, default=3.5)
    ap.add_argument("--min-area", type=int, default=3)
    ap.add_argument("--max-area", type=int, default=6000)
    ap.add_argument("--protect", action="append")
    ap.add_argument("--keep-poly", action="append")
    ap.add_argument("--split", choices=["auto", "none"], default="auto")
    ap.add_argument("--dilate", type=int, default=1)
    ap.add_argument("--fix", choices=["auto", "chroma", "fill"], default="auto",
                    help="chroma: keep the pixels' lightness, replace the colour by the fitted skin colour (colour bleeds); fill: membrane fill")
    ap.add_argument("--accumulate", help="earlier change mask to OR into NAME_change.png (chained fixes)")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    img = load_rgb(a.base)
    H, W, _ = img.shape
    if a.box:
        x0, y0, x1, y1 = [int(round(v)) for v in a.box]
        region = np.zeros((H, W), bool)
        region[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = True
    elif a.poly:
        region = poly_mask(img.shape, parse_points(a.poly))
    elif a.region_mask:
        region = load_mask(a.region_mask, img.shape)
    else:
        print("give --box, --poly or --region-mask")
        sys.exit(2)
    protect = np.zeros((H, W), bool)
    for p in (a.protect or []):
        protect |= load_mask(p, img.shape)
    keep = np.zeros((H, W), bool)
    for kp in (a.keep_poly or []):
        keep |= poly_mask(img.shape, parse_points(kp))
    bgm, bgmask, noise = background_model(img)
    info = {}
    if a.defect_mask or a.defect_poly:
        defects = np.zeros((H, W), bool)
        if a.defect_mask:
            defects |= load_mask(a.defect_mask, img.shape)
        for dp in (a.defect_poly or []):
            defects |= poly_mask(img.shape, parse_points(dp))
        defects &= region
    elif a.mode == "bg":
        dev = np.abs(img - bgm).max(-1)
        nonbg = region & (dev > 4.5)
        lab, n = ndi.label(nonbg, structure=np.ones((3, 3)))
        core, ink, _ = ink_masks(img)
        fig = ~bgmask
        big = np.zeros(n + 1, bool)
        if n:
            sizes = ndi.sum(nonbg, lab, np.arange(1, n + 1))
            big[1:] = sizes > a.max_area
            # anything touching the main figure body is not a speck
            figlab, fn = ndi.label(fig)
            if fn:
                fs = ndi.sum(fig, figlab, np.arange(1, fn + 1))
                main = figlab == (np.argmax(fs) + 1)
                touch = np.unique(lab[ndi.binary_dilation(main) & nonbg & ~ndi.binary_erosion(main)])
                tmask = np.zeros(n + 1, bool)
                tmask[touch] = True
                tmask[0] = False
                # components that are just part of the figure (overlap the main body) are excluded
                inside = np.unique(lab[main & nonbg])
                imask = np.zeros(n + 1, bool)
                imask[inside] = True
                big |= imask
        defects = (lab > 0) & ~big[lab]
        info = dict(n_specks=int(len(np.unique(lab[defects])) - (1 if defects.any() else 0)))
    else:
        defects, wsoft, fitlab, info = detect_defects(img, region, a.thresh, a.min_area, a.max_area, keep | protect)
    if a.dilate:
        defects = ndi.binary_dilation(defects, iterations=a.dilate) & region
    defects &= ~protect & ~keep
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, a.name)
    save_mask(base + "_defects.png", defects)
    if a.dry:
        print(f"[{a.name}] defects {int(defects.sum())} px  {info}")
        return
    if a.mode == "bg":
        out = img.copy()
        ys, xs = np.nonzero(defects)
        out[ys, xs] = bg_fill(bgm, noise, ys, xs, seed=3)
    else:
        fix = a.fix
        if fix == "auto":
            fix = "chroma" if (info.get("dL_mean_in_defects", 99) < 10 and "wsoft" in dir()) else "fill"
        if fix == "chroma" and "wsoft" in dir():
            wsoft[protect | keep] = 0
            out = chroma_correct(img, wsoft, fitlab, region)
        else:
            out = fill_skin(img, defects, region, split=a.split, protect_any=protect | keep)
        info["fix"] = fix
    out = np.clip(np.rint(out), 0, 255).astype(np.float32)
    out[~region] = img[~region]
    out[protect] = img[protect]
    change = (out != np.rint(img)).any(-1)
    save_rgb(base + "_result.png", out)
    if a.accumulate and os.path.exists(a.accumulate):  # OR an earlier change mask in (chained fixes on one view)
        change_all = change | load_mask(a.accumulate, img.shape)
    else:
        change_all = change
    save_mask(base + "_change.png", change_all)
    ys, xs = np.nonzero(region)
    box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(W, xs.max() + 5), min(H, ys.max() + 5))
    dv = img.copy()
    dv[defects] = dv[defects] * 0.3 + np.array([255, 0, 255]) * 0.7
    row = labelled_row([crop_up(img, box, 3), crop_up(out, box, 3), crop_up(dv, box, 3)], ["before", "after", "defects found"])
    row.save(base + "_ba3x.png")
    print(f"[{a.name}] defects {int(defects.sum())} px, changed {int(change.sum())} px  {info}")


if __name__ == "__main__":
    main()
