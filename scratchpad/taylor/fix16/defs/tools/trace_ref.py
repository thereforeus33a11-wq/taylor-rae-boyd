#!/usr/bin/env python3
"""trace_ref.py - trace interior line centrelines from an earlier version onto v14.

The output is a GUIDE: candidate strokes (strokes-JSON for defline.py) plus an
overlay for the artist to check, delete, edit and re-render with defline.py.
No pixels of the earlier version are ever copied into the art.

Usage:
  python trace_ref.py --ref OLD.png --base V14.png --out PREFIX
                      [--auto] [--fit-region x0,y0,x1,y1] [--flow]
                      [--landmarks LM.json] [--warp tps|piecewise]
                      [--region x0,y0,x1,y1 | --region-mask M.png]
                      [--thr 22] [--min-len 15] [--step 8] [--view back --kind bare]

Registration (old -> v14), backward map built in v14 coordinates:
  --auto        similarity from the two silhouettes' bounding boxes, refined by an
                ECC affine fit of the blurred silhouettes (inside --fit-region if
                given: use it when the pose differs elsewhere, e.g. the old front's
                A-pose arms). Default when no landmarks are given.
  --flow        plus a smooth dense correction: DIS optical flow between the
                silhouettes' signed-distance maps (sigma 8 px smoothing).
  --landmarks   JSON list of pairs [{"ref": [x, y], "base": [x, y]}, ...] (or
                [[[xr, yr], [xb, yb]], ...]). With --auto/--flow they correct the
                residual; alone, an affine from >= 3 pairs (similarity from 2,
                shift from 1) and then the residual. --warp tps (default, thin-plate
                spline, scipy RBF) or piecewise (piecewise affine on a Delaunay
                mesh of the landmarks plus the image corners).

Extraction (in v14 coordinates, on the warped old image): line darkness
D = grey closing (9 px) - luma > --thr, inside the old image's own skin mask
(eroded 3 px, so its outline and rim never count) and the --region; line-like
components (>= --min-len px, mean width <= 4 px); skeleton; paths split at
junctions; each path smoothed (sigma 1.5 px), spline points every --step px;
width profile from the cross-section coverage width at those points
(ends tapered to 0.15).

Optional --shade-thr 0.08: soft form-shading candidates (shade items with a
polygon, strength and feather) where the old image is darker than its local
lit skin (smoothed luma vs a 61 px grey dilation) by more than the threshold.

Writes:
  PREFIX_strokes.json    {"view": ..., "source": ..., "items": [line items with
                          "curve": "spline", "points", "widths", "guide": true]}
  PREFIX_overlay.png     v14 (dimmed) + old lines (magenta) + candidates (cyan,
                          numbered = item index), shade candidates (orange
                          outlines, with strength), region box in yellow
  PREFIX_align.png       registration check: v14 outline (green) vs warped old
                          outline (magenta); white where they coincide
  PREFIX_warped_ref.png  the warped old image (reference only, never paste it)
  PREFIX_map.npz         the backward map (map_x, map_y float32, v14 -> old)
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deflib as dl  # noqa: E402


def parse_box(s):
    return [int(float(v)) for v in s.split(',')] if s else None


def silhouette(rgb):
    return ~dl.background_mask(rgb)


def bbox_similarity(sil_ref, sil_base):
    """2x3 affine ref->base from bounding boxes (uniform scale by height)."""
    ys, xs = np.nonzero(sil_ref)
    yb, xb = np.nonzero(sil_base)
    s = (yb.max() - yb.min()) / max(ys.max() - ys.min(), 1)
    cxr, cxb = xs.mean(), xb.mean()
    ty = yb.min() - s * ys.min()
    tx = cxb - s * cxr
    return np.array([[s, 0, tx], [0, s, ty]], np.float64)


def ecc_refine(A, sil_ref, sil_base, fit_box=None, ds=0.5):
    """Refine affine ref->base with ECC on blurred silhouettes (downsampled)."""
    H, W = sil_base.shape
    h, w = int(H * ds), int(W * ds)
    r = cv2.GaussianBlur(sil_ref.astype(np.float32), (0, 0), 3)
    b = cv2.GaussianBlur(sil_base.astype(np.float32), (0, 0), 3)
    r = cv2.resize(r, (int(sil_ref.shape[1] * ds), int(sil_ref.shape[0] * ds)), interpolation=cv2.INTER_AREA)
    b = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA)
    # ECC warps the input (ref) into the template (base) frame: x_ref = M x_base
    Ainv = cv2.invertAffineTransform(A)
    M = Ainv.copy()
    M[:, 2] *= ds
    M = M.astype(np.float32)
    mask = None
    if fit_box:
        mask = np.zeros((h, w), np.uint8)
        x0, y0, x1, y1 = fit_box
        mask[int(y0 * ds):int(y1 * ds), int(x0 * ds):int(x1 * ds)] = 255
    try:
        crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
        _, M = cv2.findTransformECC(b, r, M, cv2.MOTION_AFFINE, crit, mask, 5)
        M = M.astype(np.float64)
        M[:, 2] /= ds
        return cv2.invertAffineTransform(M), True
    except cv2.error as e:
        print('ECC did not converge, keeping the bbox similarity:', str(e).splitlines()[-1][:120])
        return A, False


def affine_from_pairs(src, dst):
    """Least squares map src->dst: affine (>=3), similarity (2), shift (1)."""
    src = np.asarray(src, float)
    dst = np.asarray(dst, float)
    if len(src) >= 3:
        X = np.hstack([src, np.ones((len(src), 1))])
        sol, *_ = np.linalg.lstsq(X, dst, rcond=None)
        return sol.T
    if len(src) == 2:
        M, _ = cv2.estimateAffinePartial2D(src.astype(np.float32), dst.astype(np.float32))
        return M.astype(np.float64)
    t = dst[0] - src[0]
    return np.array([[1, 0, t[0]], [0, 1, t[1]]], float)


def backward_affine_map(A, H, W):
    Ainv = cv2.invertAffineTransform(A)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    mx = Ainv[0, 0] * xs + Ainv[0, 1] * ys + Ainv[0, 2]
    my = Ainv[1, 0] * xs + Ainv[1, 1] * ys + Ainv[1, 2]
    return mx.astype(np.float32), my.astype(np.float32)


def sdf(sil):
    inside = ndi.distance_transform_edt(sil)
    outside = ndi.distance_transform_edt(~sil)
    return (inside - outside).astype(np.float32)


def flow_refine(mx, my, ref_sil, base_sil, sigma=8.0):
    """Dense residual (base frame) aligning warped-ref SDF to the base SDF."""
    wsil = cv2.remap(ref_sil.astype(np.float32), mx, my, cv2.INTER_LINEAR) > 0.5
    a = sdf(base_sil)
    b = sdf(wsil)
    to8 = lambda d: np.clip(d * 2 + 128, 0, 255).astype(np.uint8)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f = dis.calc(to8(a), to8(b), None)          # a(p) ~ b(p + f)
    fx = cv2.GaussianBlur(f[..., 0], (0, 0), sigma)
    fy = cv2.GaussianBlur(f[..., 1], (0, 0), sigma)
    ys, xs = np.mgrid[0:mx.shape[0], 0:mx.shape[1]].astype(np.float32)
    nmx = cv2.remap(mx, xs + fx, ys + fy, cv2.INTER_LINEAR)
    nmy = cv2.remap(my, xs + fx, ys + fy, cv2.INTER_LINEAR)
    return nmx, nmy, float(np.percentile(np.hypot(fx, fy), 95))


def landmark_residual(mx, my, base_pts, ref_pts, warp='tps', stride=8):
    """Correct the backward map so base_pts map exactly onto ref_pts."""
    H, W = mx.shape
    bp = np.asarray(base_pts, float)
    rp = np.asarray(ref_pts, float)
    cur = np.stack([ndi.map_coordinates(mx, [bp[:, 1], bp[:, 0]], order=1),
                    ndi.map_coordinates(my, [bp[:, 1], bp[:, 0]], order=1)], 1)
    res = rp - cur
    gy, gx = np.mgrid[0:H:stride, 0:W:stride]
    G = np.stack([gx.ravel(), gy.ravel()], 1).astype(float)
    if warp == 'piecewise':
        from skimage.transform import PiecewiseAffineTransform
        corners = np.array([[0, 0], [W - 1, 0], [0, H - 1], [W - 1, H - 1]], float)
        src = np.vstack([bp, corners])
        dst = np.vstack([bp + res, corners])
        t = PiecewiseAffineTransform()
        t.estimate(src, dst)
        R = t(G) - G
        R[~np.isfinite(R)] = 0
    else:
        from scipy.interpolate import RBFInterpolator
        if len(bp) >= 3:
            R = RBFInterpolator(bp, res, kernel='thin_plate_spline', smoothing=0.0)(G)
        else:
            R = np.repeat(res.mean(0, keepdims=True), len(G), 0)
    rx = cv2.resize(R[:, 0].reshape(gx.shape).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    ry = cv2.resize(R[:, 1].reshape(gx.shape).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    return mx + rx, my + ry, float(np.abs(res).max())


def load_landmarks(path):
    with open(path) as f:
        d = json.load(f)
    if isinstance(d, dict):
        d = d.get('pairs', d.get('landmarks'))
    ref, base = [], []
    for p in d:
        if isinstance(p, dict):
            ref.append(p['ref'])
            base.append(p['base'])
        else:
            ref.append(p[0])
            base.append(p[1])
    return np.array(ref, float), np.array(base, float)


def extract(warped, region, thr, min_len, step, ink_L=None):
    fm = dl.figure_masks(warped)
    reg = dl.interior_region(fm, None, erode=3) & region
    L = fm['L']
    D = fm['D']
    cand = dl.line_components((D > thr) & reg, min_len=min_len)
    from skimage.morphology import skeletonize
    sk = skeletonize(cand)
    paths = dl.trace_paths(sk)
    a = warped.astype(np.float64)
    items = []
    for p in paths:
        P = p['path']
        if len(P) < min_len:
            continue
        Ps = np.stack([ndi.gaussian_filter1d(P[:, 0], 1.5, mode='nearest'),
                       ndi.gaussian_filter1d(P[:, 1], 1.5, mode='nearest')], 1)
        Ps[0], Ps[-1] = P[0], P[-1]
        seg = np.linalg.norm(np.diff(Ps, axis=0), axis=1)
        s = np.concatenate([[0], np.cumsum(seg)])
        total = s[-1]
        if total < min_len:
            continue
        n = max(2, int(round(total / step)) + 1)
        ss = np.linspace(0, total, n)
        pts = np.stack([np.interp(ss, s, Ps[:, 0]), np.interp(ss, s, Ps[:, 1])], 1)
        # widths: cross-section coverage width at points along the path
        tg = np.gradient(pts, axis=0)
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        Nn = np.stack([-tg[:, 1], tg[:, 0]], 1)
        Pr, _ = dl.refine_centres(L, pts, Nn)
        m = dl.measure_profiles(a, Pr, Nn, L=L, min_depth=10)
        iL = ink_L if ink_L is not None else 15.0
        skinL = (m['bgl'] + m['bgr']) / 2
        cov = m['area'] / np.maximum(skinL - iL, 10)
        cov = np.where(m['ok'], cov, np.nan)
        if np.isfinite(cov).sum() == 0:
            dmean = float(np.mean(D[np.clip(pts[:, 1].astype(int), 0, D.shape[0] - 1),
                                    np.clip(pts[:, 0].astype(int), 0, D.shape[1] - 1)]))
            w = np.full(n, 1.2)
        else:
            w = np.where(np.isfinite(cov), cov, np.nanmedian(cov))
            w = ndi.median_filter(w, size=3, mode='nearest')
            dmean = float(np.nanmean(skinL - m['Lc']))
        w = np.clip(w, 0.3, 4.0)
        if p['d0'] == 1:
            w[0] = 0.15
        if p['d1'] == 1:
            w[-1] = 0.15
        cr = m['core_rgb'][m['ok']]
        items.append(dict(type='line', name=f'trace_{len(items):03d}', curve='spline',
                          points=[[round(float(x), 2), round(float(y), 2)] for x, y in pts],
                          widths=[round(float(v), 2) for v in w], guide=True,
                          length=round(float(total), 1),
                          ref_core_rgb=[round(float(v)) for v in np.median(cr, 0)] if len(cr) else None,
                          ref_darkness=round(dmean, 1), free_ends=[p['d0'] == 1, p['d1'] == 1]))
    return items, cand, fm


def extract_shade(warped, region, thr, min_area=400, feather=8.0, eps=2.0):
    """Soft form-shading candidates: smoothed luma vs the local lit skin
    (grey dilation, 61 px) inside the old image's skin; depth > thr ->
    polygons. Strength is set for defline's default multiply colour, which
    gives a luma drop of about 0.26 at strength 1 (STYLE.md, tan d97).
    Clip is "skin" (not tan/pale): form shading must cross a tan line
    continuously (DECISIONS C, H3); a multiply keeps the tone step."""
    fm = dl.figure_masks(warped)
    skin = dl.interior_region(fm, None, erode=2) & region
    L = cv2.morphologyEx(fm['L'].astype(np.float32), cv2.MORPH_CLOSE,
                         cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    Lm = np.where(skin, L, 0).astype(np.float32)
    Ls = cv2.GaussianBlur(Lm, (0, 0), 3) / np.maximum(cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 3), 1e-3)
    lit = cv2.dilate(np.where(skin, Ls, 0).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    depth = np.where(skin, 1 - Ls / np.maximum(lit, 1), 0)
    tanf = fm['tan']
    items = []
    m = (depth > thr) & skin
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    for c in cnts:
        if cv2.contourArea(c) < min_area:
            continue
        poly = cv2.approxPolyDP(c, eps, True)[:, 0, :]
        mm = np.zeros_like(m)
        cv2.drawContours(mm, [c], -1, 1, -1)
        sel = mm.astype(bool)
        dmed = float(np.median(depth[sel]))
        on_tan = bool(tanf[sel].mean() > 0.5)
        items.append(dict(type='shade', name=f'shade_{len(items):03d}', polygon=poly.tolist(),
                          strength=round(min(dmed / 0.26, 1.0), 2), feather=feather,
                          clip='skin', guide=True, mostly_on='tan' if on_tan else 'pale',
                          ref_depth_median=round(dmed, 3), area=int(sel.sum())))
    return items, depth


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ref', required=True)
    ap.add_argument('--base', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--auto', action='store_true')
    ap.add_argument('--fit-region')
    ap.add_argument('--flow', action='store_true')
    ap.add_argument('--landmarks')
    ap.add_argument('--warp', default='tps', choices=['tps', 'piecewise'])
    ap.add_argument('--region')
    ap.add_argument('--region-mask')
    ap.add_argument('--thr', type=float, default=22.0)
    ap.add_argument('--min-len', type=int, default=15)
    ap.add_argument('--step', type=float, default=8.0)
    ap.add_argument('--view', choices=dl.VIEWS)
    ap.add_argument('--kind', choices=dl.KINDS)
    ap.add_argument('--no-protect', action='store_true', help='do not drop candidates inside the protect masks')
    ap.add_argument('--shade-thr', type=float, default=0.0,
                    help='also output soft form-shading candidates where the old image is darker than its local lit '
                         'skin by more than this (e.g. 0.08); 0 = off')
    a = ap.parse_args()
    ref = dl.load_rgb(a.ref)
    base = dl.load_rgb(a.base)
    H, W = base.shape[:2]
    gv, gk = dl.guess_view_kind(a.base)
    view, kind = a.view or gv, a.kind or gk
    log = {}
    sil_r, sil_b = silhouette(ref), silhouette(base)
    use_auto = a.auto or a.flow or not a.landmarks
    if use_auto:
        A = bbox_similarity(sil_r, sil_b)
        A, ok = ecc_refine(A, sil_r, sil_b, parse_box(a.fit_region))
        log['affine_ref_to_base'] = A.round(5).tolist()
        log['ecc_converged'] = ok
    lm = load_landmarks(a.landmarks) if a.landmarks else None
    if not use_auto:
        A = affine_from_pairs(lm[0], lm[1])
        log['affine_ref_to_base'] = A.round(5).tolist()
    mx, my = backward_affine_map(A, H, W)
    if a.flow:
        mx, my, f95 = flow_refine(mx, my, sil_r, sil_b)
        log['flow_p95_px'] = round(f95, 2)
    if lm is not None:
        mx, my, rmax = landmark_residual(mx, my, lm[1], lm[0], a.warp)
        log['landmark_residual_max_px_before'] = round(rmax, 2)
        cur = np.stack([ndi.map_coordinates(mx, [lm[1][:, 1], lm[1][:, 0]], order=1),
                        ndi.map_coordinates(my, [lm[1][:, 1], lm[1][:, 0]], order=1)], 1)
        log['landmark_residual_max_px_after'] = round(float(np.abs(cur - lm[0]).max()), 3)
    warped = cv2.remap(ref, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    region = np.ones((H, W), bool)
    box = parse_box(a.region)
    if box:
        region[:] = False
        region[box[1]:box[3], box[0]:box[2]] = True
    if a.region_mask:
        region &= dl.load_mask(a.region_mask, base.shape)
    if not a.no_protect and view:
        for m in dl.protect_masks(base.shape, view).values():
            region &= ~m
    # silhouette agreement (IoU) as a registration score
    wsil = cv2.remap(sil_r.astype(np.float32), mx, my, cv2.INTER_LINEAR) > 0.5
    rs = region if region.any() else np.ones_like(region)
    inter = (wsil & sil_b & rs).sum()
    uni = ((wsil | sil_b) & rs).sum()
    log['silhouette_iou_in_region'] = round(float(inter / max(uni, 1)), 4)
    style = dl.load_style() or {}
    items, cand, fm_w = extract(warped, region, a.thr, a.min_len, a.step)
    shade_items = []
    if a.shade_thr > 0:
        shade_items, depth = extract_shade(warped, region, a.shade_thr)
        items = shade_items + items      # shades first so lines render on top
    vd = (style.get('defaults') or {}).get(f'{view}_{kind}') or {}
    out = dict(view=f'{view}_{kind}' if view and kind else None,
               source=dict(ref=os.path.abspath(a.ref), base=os.path.abspath(a.base), registration=log,
                           note='GUIDES ONLY: check, delete and edit these, then render with defline.py; '
                                'never paste pixels from the reference'),
               defaults=dict(ink=vd.get('ink_rgb', (style.get('reference') or {}).get('ink_rgb', [20, 5.4, 3.5]))),
               items=items)
    d = os.path.dirname(a.out)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(a.out + '_strokes.json', 'w') as f:
        json.dump(out, f, indent=1)
    Image.fromarray(warped).save(a.out + '_warped_ref.png')
    np.savez_compressed(a.out + '_map.npz', map_x=mx, map_y=my)
    # overlay
    v = (base.astype(np.float32) * 0.55 + 255 * 0.45 * 0.35).astype(np.uint8)
    v[cand] = (255, 0, 200)
    im = Image.fromarray(v)
    dr = ImageDraw.Draw(im)
    for i, it in enumerate(items):
        if it['type'] == 'shade':
            pts = [tuple(p) for p in it['polygon']]
            dr.line(pts + [pts[0]], fill=(255, 160, 0), width=1)
            dr.text((pts[0][0] + 3, pts[0][1] + 2), f'{i} s{it["strength"]}', fill=(255, 160, 0))
            continue
        pts = [tuple(p) for p in it['points']]
        dr.line(pts, fill=(0, 230, 255), width=1)
        dr.text((pts[0][0] + 3, pts[0][1] - 10), str(i), fill=(255, 255, 0))
    if box:
        dr.rectangle(box, outline=(255, 255, 0))
    im.save(a.out + '_overlay.png')
    # alignment check: outlines
    eb = cv2.Canny(sil_b.astype(np.uint8) * 255, 50, 150) > 0
    er = cv2.Canny(wsil.astype(np.uint8) * 255, 50, 150) > 0
    al = (base.astype(np.float32) * 0.4).astype(np.uint8)
    al[cv2.dilate(eb.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0] = (0, 255, 0)
    al[cv2.dilate(er.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0] = (255, 0, 255)
    al[(cv2.dilate(eb.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) &
       (cv2.dilate(er.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)] = (255, 255, 255)
    Image.fromarray(al).save(a.out + '_align.png')
    print(f'trace_ref: {len(items) - len(shade_items)} candidate lines, {len(shade_items)} shade candidates; '
          f'registration {log}')
    print('wrote', a.out + '_{strokes.json,overlay.png,align.png,warped_ref.png,map.npz}')


if __name__ == '__main__':
    main()
