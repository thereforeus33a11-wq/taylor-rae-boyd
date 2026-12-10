#!/usr/bin/env python3
"""silhouette.py: figure / outline / rim-band / material masks and contour extraction.

Usage
  python3 silhouette.py IMAGE --out DIR [--overlay] [--no-internal]

Writes into DIR:
  bg.png            clean background pixels (white = background); thigh gap and arm gaps included
  bg_model.png      the smooth background gradient model
  figure.png        figure mask (everything that is not clean background)
  ink.png           black-line mask (hysteresis on luma)  ink_alpha.png  soft ink coverage
  outline.png       silhouette outline ink (ink within reach of the background)
  internal.png      internal ink lines (outline removed)
  band.png          rim band pixels; band_in.png (inside the line), band_out.png (outside = halo)
  skin.png hair.png cloth.png  material masks (heuristic colour classes, cleaned)
  contours.json     silhouette edge chains S* (outer edge of the black line, subpixel, ordered)
                    and internal strokes L* (skeleton centre lines), each with bbox, length, width, band side
  overlay.png       (with --overlay) contour ids drawn on a dimmed copy

Library use
  from silhouette import analyse, edge_chains
  A = analyse(img)          # dict of masks + bg model
  chains = edge_chains(img, A, roi=(x0,y0,x1,y1))
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure, morphology

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (LUMA, background_model, bilinear, chroma, ink_masks, is_bandlike, luma, save_json, save_mask,
                    save_rgb, to_u8, load_rgb, _font)

EDGE_LEVEL = 100.0  # luma iso-level used for the outer edge of black lines


# ----------------------------------------------------------------------------- masks
def material_masks(img, figure, ink, band):
    """Heuristic skin / hair / cloth classes on figure pixels that are not ink or band."""
    u8 = to_u8(img)
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    h = hsv[..., 0] * 2.0  # degrees
    s = hsv[..., 1] / 255.0
    v = hsv[..., 2] / 255.0
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    free = figure & ~ink & ~band
    # measured on the bases: skin hue 16-24 deg (tan and pale), blonde hair 30-40 deg (shadow strands ~30)
    skin = free & (h >= 3) & (h <= 27) & (s >= 0.12) & (s <= 0.75) & (v >= 0.33) & (r > g) & (g > b - 4)
    hair = free & (h > 27) & (h <= 60) & (s >= 0.10) & (v >= 0.42)
    skin &= ~hair
    white = free & (s < 0.10) & (v > 0.80)
    red = free & ((h < 8) | (h > 335)) & (s > 0.45) & (v > 0.25)
    denim = free & (h >= 195) & (h <= 240) & (s > 0.18)
    maroon = free & ((h < 12) | (h > 320)) & (s > 0.3) & (v <= 0.45)
    cloth = white | red | denim | maroon
    skin &= ~cloth
    # clean up: majority-ish smoothing
    def clean(m, k=2):
        m = ndi.binary_opening(m, iterations=1)
        m = ndi.binary_closing(m, iterations=k)
        return m & free
    return clean(skin), clean(hair), clean(cloth), {"white": white, "red": red, "denim": denim, "maroon": maroon}


def analyse(img, cache=None):
    H, W, _ = img.shape
    bgm, bgmask, noise = background_model(img, cache=cache)
    core, ink, alpha = ink_masks(img)
    # figure = not clean background; keep thin AA pixels with the figure
    figure = ~bgmask
    lab, n = ndi.label(figure)
    specks = np.zeros_like(figure)
    if n:
        sizes = ndi.sum(figure, lab, np.arange(1, n + 1))
        small = np.zeros(n + 1, bool)
        small[1:] = sizes < 12
        specks = small[lab]
    dist_bg = ndi.distance_transform_edt(~bgmask)
    # silhouette ink: ink within reach of the background (a halo band can sit between)
    outline = ink & (dist_bg <= 12)
    # keep only the parts connected to an ink pixel that is really close to bg (or to a halo)
    lab, n = ndi.label(outline, structure=np.ones((3, 3)))
    if n:
        near = outline & (dist_bg <= 3.5)
        ok = np.zeros(n + 1, bool)
        ok[np.unique(lab[near])] = True
        ok[0] = False
        outline = ok[lab]
    internal = ink & ~ndi.binary_dilation(outline, iterations=1)
    d_out = ndi.distance_transform_edt(~outline)
    bandc = is_bandlike(img) & ~ink & ~bgmask & (d_out <= 14) & (dist_bg <= 28)
    # the white shirt is also near-neutral: exclude very bright neutral pixels far from the line
    bandc &= ~((chroma(img) < 10) & (luma(img) > 226))
    lab, n = ndi.label(bandc)
    band_out = np.zeros_like(bandc)
    if n:
        touch = np.zeros(n + 1, bool)
        touch[np.unique(lab[ndi.binary_dilation(bgmask) & bandc])] = True
        touch[0] = False
        band_out = touch[lab]
    band_in = bandc & ~band_out
    skin, hair, cloth, sub = material_masks(img, figure, ink, bandc)
    return dict(bg_model=bgm, bg=bgmask, noise=noise, figure=figure, specks=specks, ink=ink, ink_core=core,
                ink_alpha=alpha, outline=outline, internal=internal, band=bandc, band_in=band_in,
                band_out=band_out, skin=skin, hair=hair, cloth=cloth, sub=sub, dist_bg=dist_bg)


# ----------------------------------------------------------------------------- outer edge chains
def _classify_walk(img, bgm, P, nb, maxt=16.0, bg_tol=8.0, bg_chroma=10.0):
    """Walk from points P along unit normals nb (toward the bright side). Return 'outer' bool per point:
    True when the walk reaches clean background before skin/hair/cloth (band or grey fringe may be crossed)."""
    ts = np.arange(1.5, maxt + 0.01, 1.0)
    N = len(P)
    res = np.zeros(N, np.int8)  # 0 undecided, 1 outer, -1 inner
    for t in ts:
        q = P + nb * t
        xs = np.clip(np.rint(q[:, 0]).astype(int), 0, img.shape[1] - 1)
        ys = np.clip(np.rint(q[:, 1]).astype(int), 0, img.shape[0] - 1)
        c = img[ys, xs]
        L = c @ LUMA
        bgl = (np.abs(c - bgm[ys, xs]).max(-1) < bg_tol) & (chroma(c) < bg_chroma)
        inkp = L < EDGE_LEVEL
        bandp = is_bandlike(c) & ~bgl
        und = res == 0
        res[und & bgl] = 1
        res[und & ~bgl & inkp] = -1
        res[und & ~bgl & ~inkp & ~bandp] = -1
    return res == 1


def edge_chains(img, A, roi=None, level=EDGE_LEVEL, min_len=8):
    """Outer edges of black outline strokes as ordered subpixel chains.

    Returns a list of dicts {pts (N,2) float x,y, out (N,2) unit normals pointing OUT (toward background),
    closed bool}. Inward normal = -out.
    """
    H, W, _ = img.shape
    if roi is None:
        x0, y0, x1, y1 = 0, 0, W, H
    else:
        x0, y0, x1, y1 = [int(round(v)) for v in roi]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(W, x1), min(H, y1)
    L = luma(img[y0:y1, x0:x1]).astype(np.float64)
    # pad with bright so contours close at roi borders are still produced as open chains
    conts = measure.find_contours(L, level)
    bgm = A["bg_model"]
    chains = []
    for c in conts:
        if len(c) < min_len:
            continue
        P = np.column_stack([c[:, 1] + x0, c[:, 0] + y0])
        closed = np.hypot(*(P[0] - P[-1])) < 1e-6
        if closed:
            P = P[:-1]
        if len(P) < min_len:
            continue
        d = np.gradient(P, axis=0) if not closed else (np.roll(P, -1, 0) - np.roll(P, 1, 0))
        t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
        n = np.column_stack([-t[:, 1], t[:, 0]])
        Lp = bilinear(luma(img), P[:, 0] + n[:, 0] * 1.2, P[:, 1] + n[:, 1] * 1.2)
        Lm = bilinear(luma(img), P[:, 0] - n[:, 0] * 1.2, P[:, 1] - n[:, 1] * 1.2)
        sgn = np.sign(Lp - Lm)
        sgn = np.sign(ndi.uniform_filter1d(sgn, 9, mode="wrap" if closed else "nearest") + 1e-3)
        nb = n * sgn[:, None]
        outer = _classify_walk(img, bgm, P, nb, bg_tol=A.get("bg_tol", 8.0), bg_chroma=A.get("bg_chroma", 10.0))
        # close tiny gaps in the outer flag, then cut into runs
        o = ndi.binary_closing(outer, structure=np.ones(5)) if len(outer) > 5 else outer
        o = o & ndi.binary_dilation(outer, structure=np.ones(5))
        idx = np.nonzero(o)[0]
        if len(idx) == 0:
            continue
        if closed and o.all():
            chains.append(dict(pts=P, out=nb, closed=True))
            continue
        runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        if closed and len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(P) - 1:
            runs[0] = np.concatenate([runs[-1], runs[0]])
            runs = runs[:-1]
        for r in runs:
            if len(r) >= min_len:
                chains.append(dict(pts=P[r], out=nb[r], closed=False))
    return chains


# ----------------------------------------------------------------------------- internal strokes
def skeleton_branches(mask, min_len=6):
    """Decompose a binary line mask into skeleton branches (ordered pixel paths, x,y)."""
    sk = morphology.skeletonize(mask)
    if not sk.any():
        return []
    k = np.ones((3, 3), np.uint8)
    nb = cv2.filter2D(sk.astype(np.uint8), -1, k, borderType=cv2.BORDER_CONSTANT) - sk.astype(np.uint8)
    junction = sk & (nb >= 3)
    paths = sk & ~ndi.binary_dilation(junction, structure=np.ones((3, 3)))
    lab, n = ndi.label(paths, structure=np.ones((3, 3)))
    out = []
    objs = ndi.find_objects(lab)
    for i, sl in enumerate(objs, start=1):
        sub = lab[sl] == i
        ys, xs = np.nonzero(sub)
        if len(xs) < min_len:
            continue
        ys = ys + sl[0].start
        xs = xs + sl[1].start
        pix = set(zip(xs.tolist(), ys.tolist()))
        # neighbour counts inside the branch
        def nbrs(p):
            x, y = p
            return [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and (x + dx, y + dy) in pix]
        ends = [p for p in pix if len(nbrs(p)) <= 1]
        start = ends[0] if ends else next(iter(pix))
        order = [start]
        seen = {start}
        cur = start
        while True:
            cand = [q for q in nbrs(cur) if q not in seen]
            if not cand:
                break
            # prefer 4-neighbours for a clean walk
            cand.sort(key=lambda q: abs(q[0] - cur[0]) + abs(q[1] - cur[1]))
            cur = cand[0]
            order.append(cur)
            seen.add(cur)
        if len(order) >= min_len:
            out.append(np.array(order, float))
    return out


# ----------------------------------------------------------------------------- CLI
def contours_json(img, A, with_internal=True):
    chains = edge_chains(img, A)
    chains.sort(key=lambda c: -len(c["pts"]))
    H, W, _ = img.shape
    items = []
    dt_ink = ndi.distance_transform_edt(A["ink"])
    for i, c in enumerate(chains):
        P = c["pts"]
        # band side statistics: sample 2..6 px inside and outside the line
        inw = -c["out"]
        def frac(mask, sign):
            hits = []
            for t in (3.0, 5.0, 7.0):
                q = P + inw * t * sign
                xs = np.clip(np.rint(q[:, 0]).astype(int), 0, W - 1)
                ys = np.clip(np.rint(q[:, 1]).astype(int), 0, H - 1)
                hits.append(mask[ys, xs])
            return float(np.mean(np.any(hits, 0)))
        seglen = float(np.hypot(*np.diff(P, axis=0).T).sum())
        items.append(dict(id=f"S{i}", type="silhouette_edge", closed=bool(c["closed"]), length=round(seglen, 1),
                          bbox=[float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())],
                          band_inside=round(frac(A["band"], 1), 3), band_outside=round(frac(A["band"], -1), 3),
                          pts=np.round(P, 2).tolist(), out=np.round(c["out"], 3).tolist()))
    if with_internal:
        br = skeleton_branches(A["internal"], min_len=8)
        br.sort(key=lambda b: -len(b))
        for j, b in enumerate(br):
            xs = b[:, 0].astype(int)
            ys = b[:, 1].astype(int)
            w = 2 * dt_ink[ys, xs]
            items.append(dict(id=f"L{j}", type="internal_stroke", closed=False, length=float(len(b)),
                              bbox=[float(b[:, 0].min()), float(b[:, 1].min()), float(b[:, 0].max()), float(b[:, 1].max())],
                              width_med=round(float(np.median(w)), 2),
                              pts=b.tolist()))
    return items


def draw_overlay(img, A, items, path):
    base = Image.fromarray(to_u8(img * 0.55 + 255 * 0.45))
    d = ImageDraw.Draw(base)
    f = _font(13)
    pal = [(230, 25, 75), (60, 180, 75), (0, 130, 200), (245, 130, 48), (145, 30, 180), (70, 240, 240), (240, 50, 230),
           (0, 128, 128), (170, 110, 40), (128, 0, 0)]
    for k, it in enumerate(items):
        P = np.array(it["pts"])
        col = pal[k % len(pal)] if it["type"] == "silhouette_edge" else (90, 90, 90)
        if len(P) > 1:
            d.line([tuple(p) for p in P[:: max(1, len(P) // 400)]] + [tuple(P[-1])], fill=col, width=2 if it["type"] == "silhouette_edge" else 1)
        if it["type"] == "silhouette_edge" or it["length"] > 40:
            m = P[len(P) // 2]
            d.text((m[0] + 3, m[1] - 7), it["id"], fill=col, font=f)
    base.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--out", required=True)
    ap.add_argument("--overlay", action="store_true")
    ap.add_argument("--no-internal", action="store_true")
    a = ap.parse_args()
    img = load_rgb(a.image)
    os.makedirs(a.out, exist_ok=True)
    A = analyse(img, cache=os.path.join(a.out, "bgcache.npz"))
    for k in ("bg", "figure", "ink", "outline", "internal", "band", "band_in", "band_out", "skin", "hair", "cloth", "specks"):
        save_mask(os.path.join(a.out, f"{k}.png"), A[k])
    save_mask(os.path.join(a.out, "ink_alpha.png"), A["ink_alpha"])
    save_rgb(os.path.join(a.out, "bg_model.png"), A["bg_model"])
    items = contours_json(img, A, with_internal=not a.no_internal)
    save_json(os.path.join(a.out, "contours.json"), dict(image=os.path.abspath(a.image), size=[img.shape[1], img.shape[0]],
                                                          bg_noise=A["noise"], contours=items))
    if a.overlay:
        draw_overlay(img, A, items, os.path.join(a.out, "overlay.png"))
    ns = sum(1 for i in items if i["type"] == "silhouette_edge")
    print(f"wrote masks + {ns} silhouette chains, {len(items) - ns} internal strokes to {a.out}  (bg noise {A['noise']:.2f})")


if __name__ == "__main__":
    main()
