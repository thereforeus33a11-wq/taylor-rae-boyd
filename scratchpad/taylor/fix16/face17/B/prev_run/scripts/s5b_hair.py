#!/usr/bin/env python3
"""s5b_hair.py - hair silhouette clean-up and layered locks (DECISIONS V2), second version.
silhouette(): the head outline is L006 (+ L046 on the right). Its lower-left end (r1's hair spilled past the v16
  mask there, so the mask cut it with a hard edge) is rerouted inside the mask onto v14's own outline at (639.5, 436);
  every pixel inside the mask but outside the outline (> 4 px from it; > 0 px along the rerouted part) becomes
  v14's background bytes (this also removes the faint ghost arcs of old outlines in the background).
add_hair(): one pointed lock lying over the outer edge of the right curtain (rim band and shine inside it, cel
  shadow on the curtain under its inner edge), lock-separation strokes with cel shadow wedges, three flyaways.
"""
import os, sys, json
import numpy as np, cv2
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from f17lib import luma
from draw import spline, taper_w, stroke, fill, comp, mult, INK, arclen

HAIR_SH = np.array([0.86, 0.83, 0.80])
SHINE = np.array([252., 250., 244.])
NEW_LL = [(639.5, 436.5), (636.5, 426.0), (633.0, 413.0), (629.5, 398.0), (627.0, 383.0)]


def L(J, lid):
    for l in J['lines']:
        if l['id'] == lid:
            return np.array(l['pts'], float)
    raise KeyError(lid)


def outline(J):
    A = L(J, 'L006')            # starts at the lower left (604.8, 437.9), ends right (970.9, 366.8)
    B = L(J, 'L046')            # (991.1, 437.9) -> (969.7, 364.4)
    i0 = int(np.nonzero(A[:, 1] <= 371.0)[0][0])
    new = spline(NEW_LL + [tuple(A[i0])], step=0.25)
    sil = np.vstack([new[:-1], A[i0:], B[::-1]])
    return sil, new


def bg_fill(img, v14, m, seed=11):
    """m pixels -> v14 bytes where v14 is background, else v14 background bytes sampled nearby."""
    H, W = m.shape
    out = img.copy()
    v14bg = (np.abs(v14 - 202.0).max(-1) < 12) & ((v14.max(-1) - v14.min(-1)) < 8)
    # strict: not within 3 px of anything that is not background (v14's own anti-aliased halos of its old
    # outline and ahoge would otherwise come back as faint ghost arcs)
    v14bg &= ~ndi.binary_dilation(~v14bg, iterations=3)
    a = m & v14bg
    out[a] = v14[a]
    b = m & ~v14bg
    if b.any():
        rng = np.random.default_rng(seed)
        ys, xs = np.nonzero(b)
        res = np.full((len(ys), 3), 202.0); done = np.zeros(len(ys), bool)
        for t in range(80):
            yy = np.clip(ys + rng.integers(-30, 31, len(ys)), 0, H - 1)
            xx = np.clip(xs + rng.integers(-30, 31, len(ys)), 0, W - 1)
            ok = v14bg[yy, xx] & ~done
            res[ok] = v14[yy[ok], xx[ok]]; done |= ok
            if done.all():
                break
        out[ys, xs] = res
    return out


def ahoge_mask(s1, inside):
    """The ahoge (antenna strand) of the warped r1 head: non-background pixels above the crown, outside the head
    outline, in the component that touches the crown; dilated 1 px for its anti-aliased edge."""
    H, W = inside.shape
    yy, xx = np.mgrid[0:H, 0:W]
    nonbg = (np.abs(s1 - 202.0).max(-1) > 34) | ((s1.max(-1) - s1.min(-1)) > 22)
    cand = nonbg & ~ndi.binary_erosion(inside, iterations=2) & (yy < 110) & (xx > 740) & (xx < 985)
    lb, n = ndi.label(cand, np.ones((3, 3)))
    if not n:
        return np.zeros((H, W), bool)
    crown = ndi.binary_dilation(inside, iterations=3) & ~inside
    ids = [i for i in range(1, n + 1) if (crown & (lb == i)).any() and (lb == i).sum() > 80]
    return ndi.binary_dilation(np.isin(lb, ids), iterations=2)


def silhouette(img, v14, allowed, J, s1=None):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    sil, new = outline(J)
    poly = np.vstack([sil, [(991.1, 440.0), (639.5, 440.0)]])
    inside = np.zeros((H, W), np.uint8)
    cv2.fillPoly(inside, [np.rint(poly * 8).astype(np.int32)], 1, shift=3)
    inside = inside > 0
    d_out = ndi.distance_transform_edt(~inside)
    # distance to the rerouted part only
    rr = np.zeros((H, W), np.uint8)
    cv2.polylines(rr, [np.rint(new * 8).astype(np.int32)], False, 1, 1, shift=3)
    d_new = ndi.distance_transform_edt(rr == 0)
    near_new = d_new < 6
    reset = allowed & (yy < 437) & ~inside & ((d_out > 4.0) | (near_new & (d_out > 0.0)))
    # rows below the rerouted outline's start: everything left of it goes (r1's spilled hair)
    reset |= allowed & (yy >= 365) & (yy < 437) & ~inside & (xx < 660)
    aho = np.zeros((H, W), bool)
    if s1 is not None:
        aho = ahoge_mask(s1, inside)
        reset &= ~aho
    out = bg_fill(img, v14, reset)
    if s1 is not None:
        out[aho] = s1[aho]
    # ink the rerouted part (tapered into the old outline at its top end, v14's line at the bottom)
    C = new
    w = taper_w(C, 2.5, t0=0, t1=8, wmin=1.6)
    out = comp(out, stroke((H, W), C, w), INK)
    return out, dict(reset_px=int(reset.sum()), inside=inside, ahoge_px=int(aho.sum()))


def sample(img, m):
    return np.median(img[m], axis=0) if m.sum() > 20 else None


def side_in(P, O, N, d):
    """Pick the offset sign that puts O + N*d inside polygon P."""
    mid = len(O) // 2
    for s in (1, -1):
        q = O[mid] + N[mid] * d * s
        if cv2.pointPolygonTest(P.astype(np.float32), (float(q[0]), float(q[1])), False) > 0:
            return s
    return 1


def normals(C):
    T = np.gradient(C, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    return np.stack([-T[:, 1], T[:, 0]], 1)


def add_hair(img, lab):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    out = img.copy()
    ink = np.zeros((H, W), np.float32)
    hairtone = sample(img, (lab == 2) & (np.abs(xx - 945) < 8) & (np.abs(yy - 300) < 30) & (luma(img) > 185))
    rimtone = sample(img, (lab == 13) & (xx > 940) & (yy > 240) & (yy < 360))
    if hairtone is None:
        hairtone = np.array([237., 214., 178.])
    if rimtone is None:
        rimtone = np.array([232., 246., 250.])
    # ---- 1. right lock over the outer edge of the right curtain: pointed top on the outline, pointed tip at (990,405)
    O = spline([(958.6, 246.0), (962.5, 275.0), (967.5, 305.0), (974.0, 340.0), (981.5, 372.0), (990.0, 405.0)], step=0.1)
    I = spline([(990.0, 405.0), (978.5, 382.0), (968.0, 345.0), (958.5, 300.0), (954.0, 268.0), (958.6, 246.0)], step=0.1)
    P = np.vstack([O, I[1:]])
    cov = fill((H, W), P, sigma=0.35)
    out = comp(out, cov, hairtone)
    NO = normals(O)
    s_in = side_in(P, O, NO, 4.0)
    Rb = O + NO * s_in * 2.6
    out = comp(out, stroke((H, W), Rb, taper_w(Rb, 3.2, t0=14, t1=16, wmin=0.3)) * cov, rimtone)
    Sm = O + NO * s_in * 7.0
    k0, k1 = int(len(Sm) * 0.18), int(len(Sm) * 0.62)
    Sm = Sm[k0:k1]
    out = comp(out, stroke((H, W), Sm, taper_w(Sm, 1.5, t0=10, t1=12, wmin=0.2)) * cov, SHINE)
    NI = normals(I)
    s_out = -side_in(P, I, NI, 3.0)
    Ish = I + NI * s_out * 3.2
    shc = stroke((H, W), Ish, taper_w(Ish, 5.0, t0=18, t1=22, wmin=0.3)) * (1 - cov)
    out = mult(out, shc * np.isin(lab, [2, 13]), HAIR_SH)
    ink = np.maximum(ink, stroke((H, W), O, taper_w(O, 2.5, t0=0, t1=12, wmin=0.5)))
    ink = np.maximum(ink, stroke((H, W), I, taper_w(I, 1.7, t0=10, t1=14, wmin=0.4)))
    # ---- 2. lock-separation strokes inside the curtains with a cel shadow wedge on one side
    seps = [
        ([(906.0, 270.0), (918.0, 318.0), (931.0, 372.0), (943.0, 428.0)], 1.6, +1),
        ([(931.0, 222.0), (940.0, 272.0), (945.0, 322.0), (948.0, 372.0)], 1.4, +1),
        ([(885.0, 300.0), (893.0, 340.0), (899.0, 380.0)], 1.2, +1),
        ([(668.0, 236.0), (661.0, 270.0), (657.0, 305.0)], 1.3, -1),
        ([(700.0, 360.0), (708.0, 395.0), (716.0, 430.0)], 1.3, -1),
        ([(652.0, 330.0), (646.0, 370.0), (643.0, 410.0)], 1.2, -1),
    ]
    for pts, wmax, sgn in seps:
        C = spline(pts, step=0.1)
        ink = np.maximum(ink, stroke((H, W), C, taper_w(C, wmax, t0=14, t1=22, wmin=0.3)))
        Cs = C + normals(C) * sgn * 2.8
        sh = stroke((H, W), Cs, taper_w(Cs, 4.0, t0=18, t1=26, wmin=0.2))
        out = mult(out, sh * np.isin(lab, [2, 13]) * (1 - cov), HAIR_SH)
    # ---- 3. loose flyaway strands (thin, tapered, partly outside the silhouette; inside the v16 mask)
    strands = [
        [(955.0, 205.0), (968.0, 238.0), (977.0, 276.0), (981.0, 300.0)],
        [(652.0, 198.0), (641.0, 226.0), (634.0, 258.0), (632.0, 284.0)],
    ]
    for pts in strands:
        C = spline(pts, step=0.1)
        ink = np.maximum(ink, stroke((H, W), C, taper_w(C, 1.1, t0=10, t1=14, wmin=0.25)))
    out = comp(out, ink, INK)
    return out
