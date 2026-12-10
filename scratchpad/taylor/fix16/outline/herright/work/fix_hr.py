"""fix_hl.py: hand-placed junction / shape repairs for the her-right view, used as driver 'paint' ops.

Each public function f(ctx, k) returns a new float image for kind k ('bare' / 'clothed').
Strokes are fitted vector curves rendered supersampled (paint_back); old ink in a zone is removed with a
side-split membrane fill (each side of the new line filled from its own side) before the new line is drawn.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import paint_hr as pb
from common import is_bandlike, luma, chroma

INK = (14, 8, 9)
BAND_SH = (176, 185, 198)
BAND_LT = (197, 206, 217)


def signed_side(shape, pts, mask):
    """Signed normal distance of the mask pixels to the dense curve through pts (left normal positive)."""
    Z, _ = pb.dense_curve(pts)
    t, n = pb._frame(Z)
    ys, xs = np.nonzero(mask)
    P = np.column_stack([xs, ys]).astype(float)
    _, k = cKDTree(Z).query(P)
    d = ((P - Z[k]) * n[k]).sum(1)
    out = np.zeros(shape[:2])
    out[ys, xs] = d
    return out


def remove_old(img, zone, pts, dark=85, extra=None, ring=3, grain=False):
    """Fill old ink inside `zone` (core luma < dark plus its anti-aliased fringe) and `extra` pixels, each side of the
    new curve from its own side. Hole parts with no clean neighbour on their side are left as they are."""
    L = luma(img)
    core = zone & (L < dark)
    clean_ref = zone & ~ndi.binary_dilation(L < dark, iterations=2)
    Lref = np.median(L[clean_ref]) if clean_ref.any() else 180.0
    fringe = ndi.binary_dilation(core, iterations=1) & zone & (L < Lref - 18)
    hole = core | fringe
    if extra is not None:
        hole |= extra & zone
    if not hole.any():
        return img
    big = ndi.binary_dilation(zone, iterations=ring + 2)
    sd = signed_side(img.shape, pts, big)
    known = big & ~hole & ~ndi.binary_dilation(L < dark, iterations=1)
    out = img.astype(np.float32).copy()
    for s in (-1, 1):
        hs = hole & ((sd < 0) if s < 0 else (sd >= 0))
        ks = known & ((sd < 0) if s < 0 else (sd >= 0))
        if not (hs.any() and ks.any()):
            continue
        lab, n = ndi.label(hs, structure=np.ones((3, 3)))
        touch = ndi.binary_dilation(ks, structure=np.ones((3, 3)))
        okl = np.zeros(n + 1, bool)
        okl[np.unique(lab[touch & hs])] = True
        okl[0] = False
        hs = okl[lab]
        if hs.any():
            out = pb.fill_hole(out, hs, ks, grain=grain)
    return out


def restroke(img, pts, widths, zone_poly=None, zone=None, color=INK, dark=125, extra=None, cap=False):
    if zone is None:
        zone = pb.pmask(img.shape, zone_poly)
    out = remove_old(img, zone, pts, dark=dark, extra=extra)
    out, _, _ = pb.stroke(out, pts, widths, color, cap=cap)
    return out


def ink_of(ctx, k, x0, y0, x1, y1):
    sub = ctx.img[k][y0:y1, x0:x1].reshape(-1, 3)
    L = luma(sub)
    d = sub[L <= np.percentile(L, 3)]
    return tuple(np.median(d, 0)) if len(d) else INK


# ------------------------------------------------------------------ shoulder / hair junctions (bare)
def new_dark_specks(ctx, k):
    """Tiny isolated dark specks that earlier ops left in places that were light in v14: put the v14 pixels back."""
    img = ctx.img[k]
    base = ctx.base[k]
    Lc, Lb = luma(img), luma(base)
    lab, n = ndi.label(Lc < 100, structure=np.ones((3, 3)))
    if n == 0:
        return img
    sizes = ndi.sum(np.ones_like(Lc), lab, np.arange(1, n + 1))
    out = img.copy()
    for j in np.nonzero(sizes <= 30)[0] + 1:
        m = lab == j
        if not ctx.chg[k][m].any() or (Lb[m] > 140).mean() < 0.5:
            continue
        m = ndi.binary_dilation(m, iterations=1) & (Lb > 120)
        out[m] = base[m]
    return out


# ------------------------------------------------------------------ feet: interior restore + medial heel line (bare)


# ================================================================== her-right specific paint ops
# (positions measured on the her-right v14 image; the her-left job's repairs, mirrored, were the starting point)
from scipy.ndimage import binary_dilation as _bd  # noqa: E402


def underbust_join(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 943, 638, 983, 648)
    pts = [(973.0, 643.4), (978.0, 642.8), (983.0, 642.0), (986.5, 641.5), (989.0, 641.2)]
    return restroke(img, pts, [2.1, 2.0, 1.9, 1.7, 1.5], zone_poly="990,637;971,639;971,647;990,645", color=ink)


def vline_fix(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 951, 1095, 968, 1125)
    pts = [(962.8, 1124), (963.4, 1134), (965.1, 1144), (967.0, 1154), (968.8, 1163), (970.4, 1170), (971.7, 1175.5)]
    return restroke(img, pts, [2.8, 2.7, 2.5, 2.2, 1.9, 1.5, 1.1],
                    zone_poly="966,1122;957,1122;961,1146;965,1162;968,1172;971,1178;974,1176;971,1160;968,1144", color=ink)


def deltoid_front(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 821, 560, 837, 600)
    pts = [(821.0, 478.5), (826.5, 484.0), (833.0, 492.0), (838.2, 503.0), (841.4, 516.0), (842.0, 529.0), (840.2, 541.0),
           (836.8, 553.0), (833.2, 565.0), (830.2, 578.0), (828.0, 591.0), (826.8, 602.0), (826.3, 611.0)]
    zone = pb.pmask(img.shape, "817,474;813,481;831,496;835,516;835,538;822,590;831,590;846,540;847,505;837,486;825,474")
    keep = pb.pmask(img.shape, "863,476;801,462;799,470;863,488")  # the shoulder top line
    out = remove_old(img, zone & ~keep, pts, extra=None)
    out, _, _ = pb.stroke(out, pts, [1.5, 1.8, 2.0, 1.9, 1.6, 1.4, 1.5, 2.0, 2.5, 2.9, 3.1, 3.2, 3.2], ink)
    return out


def shorts_hem_back(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 663, 1120, 683, 1140)
    pts = [(667.0, 1138.0), (663.8, 1142.0), (660.7, 1146.0), (657.4, 1149.6), (654.0, 1153.0), (650.6, 1156.2), (647.4, 1159.0)]
    return restroke(img, pts, [2.6, 2.6, 2.5, 2.4, 2.2, 1.9, 1.6],
                    zone_poly="667,1134;660,1124;650,1132;647,1156;650,1160;659,1152;666,1143", color=ink)


def sharpen_region(img, poly, amount=0.9, sigma=1.1, thr=6.0):
    img = img.astype(np.float32)
    m = pb.pmask(img.shape, poly)
    bl = np.stack([ndi.gaussian_filter(img[..., c], sigma) for c in range(3)], -1)
    hp = img - bl
    mag = np.abs(hp).max(-1)
    w = np.clip((mag - thr) / thr, 0, 1)[..., None] * amount
    out = img + hp * w
    out = np.clip(out, 0, 255)
    res = img.copy()
    res[m] = out[m]
    return res
