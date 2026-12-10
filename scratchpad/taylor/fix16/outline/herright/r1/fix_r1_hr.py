"""fix_r1_hr.py: fix-round-1 repairs for the her-right view (driver 'paint' ops f(ctx, k) -> image).

Lines are re-inked with restroke.restroke (fitted centre on a guide traced from the v14 line, steady width,
supersampled; the pixels beside the line taken from just beyond the old line so no ghost is left). The rim band is
laid afterwards by the global band pass (r1band_hr)."""
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herright/work")
from common import luma, chroma, poly_mask, parse_points, background_model, bg_fill, is_bandlike  # noqa: E402
import paint_hr as pb  # noqa: E402
from fix_hr import signed_side  # noqa: E402
from restroke import restroke, smoothstep  # noqa: E402

INK = (20.0, 11.0, 13.0)
STROKES = []   # (name, kind, guide, params) for curves.json


def _rec(name, k, guide, **kw):
    STROKES.append({"name": name, "kind": k, "guide": [list(map(float, p)) for p in guide],
                    **{a: (b if isinstance(b, (int, float, str, list, tuple)) or b is None else str(b)) for a, b in kw.items()}})


def on_guide(u, cn):
    """c_override: the new line follows the guide exactly (the guide is a smoothed trace of the v14 line)"""
    return np.zeros_like(cn)


def _rs(ctx, k, name, guide, src=None, img=None, **kw):
    _rec(name, k, guide, **{a: b for a, b in kw.items() if a not in ("path_src", "band", "protect", "c_override")})
    s = ctx.base[k] if src is None else src
    cur = ctx.img[k] if img is None else img
    out, _ = restroke(cur, s, guide, protect=ctx.prot(k), **kw)
    return out


def smooth_pts(P, sig=1.5):
    P = np.asarray(P, float)
    Q = P.copy()
    Q[1:-1] = ndi.gaussian_filter1d(P, sig, axis=0, mode="nearest")[1:-1]
    return [tuple(map(float, q)) for q in Q]


def restore_base(poly, kinds=("bare", "clothed")):
    """put the v14 pixels back inside poly (a defect the v16 pipeline made there is undone before re-inking)"""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32).copy()
        if k not in kinds:
            return img
        m = pb.pmask(img.shape, poly) & ~ctx.prot(k)
        img[m] = ctx.base[k][m]
        return img
    return f


# ---------------------------------------------------------------- arm back: one stroke shoulder .. wrist (A6, A11, H8)
ARM_B = smooth_pts([(718.1, 612.1), (717.1, 632.1), (715.5, 652.0), (715.1, 672.0), (715.3, 692.0), (714.0, 712.0),
                    (713.4, 731.9), (712.9, 751.9), (712.0, 771.9), (710.4, 786.9), (709.0, 802.0), (710.5, 816.9),
                    (712.0, 831.9), (712.6, 851.9), (714.3, 871.9), (716.3, 891.8), (718.5, 911.7), (721.4, 931.5),
                    (723.4, 944.8), (724.8, 954.8), (726.3, 964.7), (728.0, 974.6), (729.7, 984.4), (730.9, 994.3),
                    (731.9, 1004.2), (733.6, 1014.2), (734.7, 1024.1), (735.9, 1034.0), (737.1, 1044.0), (738.1, 1053.9),
                    (738.7, 1063.9), (739.2, 1069.4)], 1.0)


def arm_back(ctx, k):
    """one steady stroke (3.8 px, shadow side) on v14's path from the deltoid to the wrist; the pixels beside it come
    from the current image beyond its line (v14 there after the junction rebuild)"""
    G = ARM_B if k == "bare" else ARM_B[:-2]    # clothed: the glove cuff's corner starts at y ~1060
    return _rs(ctx, k, "armBack", G, src=ctx.img[k], R=5, width=3.8, smooth=6, c_override=on_guide, ramp=12)


# ---------------------------------------------------------------- forearm over the buttock top / shorts back corner (T)
FILLET = "704,962;731,962;733,1000;733,1013;704,1013"
BUTT_END = [(706.0, 1014.6), (708.6, 1012.0), (711.0, 1009.2), (713.8, 1006.3), (716.7, 1003.5), (719.7, 1001.0),
            (722.6, 998.1), (725.7, 995.4), (728.6, 993.2)]
TZONE = "706,984;729.5,984;731,994;730,1006;706,1018"


def junction_t(ctx, k):
    """The forearm hangs in front of the hip: the buttock contour (bare) / the shorts' back line (clothed) ends on the
    unbroken forearm line as a T with a short tuck taper (v16 had fused them into a rounded fillet). The fillet area
    is v14 again first; in the zone, the old line end is removed (background above the buttock line, buttock skin /
    shorts below it) and the line end is stroked thinning into the forearm line."""
    img = ctx.img[k].astype(np.float32).copy()
    sh = img.shape
    m = pb.pmask(sh, FILLET) & ~ctx.prot(k)
    img[m] = ctx.base[k][m]
    zone = pb.pmask(sh, TZONE) & ~ctx.prot(k)
    s = signed_side(sh, BUTT_END + [(733.0, 990.5)], ndi.binary_dilation(zone, iterations=6))
    below_sign = np.sign(s[1012, 712])
    below = (s * below_sign) > 0
    L = luma(img)
    inkm = ndi.binary_dilation(L < 120, iterations=1)
    bgm, _, noise = background_model(ctx.base[k])
    out = img.copy()
    above = zone & ~below
    ys, xs = np.nonzero(above)
    out[ys, xs] = bg_fill(bgm, noise, ys, xs, seed=7)
    hole = zone & below
    ring = ndi.binary_dilation(zone, iterations=4) & below & ~inkm & ~zone
    if k == "bare":
        ring &= (img[..., 0] - img[..., 2] > 30)
    out = pb.fill_hole(out, hole, ring, grain=False)
    wB = 3.2 if k == "bare" else 3.8
    _rec("buttEndT", k, BUTT_END, width=[wB, wB, wB, wB, 2.8, 2.3, 1.9, 1.6, 1.4])
    out, _, _ = pb.stroke(out, BUTT_END, [wB, wB, wB, wB, 2.8, 2.3, 1.9, 1.6, 1.4], INK)
    return out


# ---------------------------------------------------------------- forearm front over the hip, into the hand (A13, K8-10)
FA_F = smooth_pts([(802.0, 900.0), (801.1, 916.0), (799.8, 932.0), (798.8, 948.0), (797.6, 964.0), (797.3, 979.9),
                   (797.1, 995.8), (796.9, 1011.8), (797.0, 1027.9), (797.4, 1043.9), (797.6, 1059.9), (798.4, 1071.9),
                   (799.7, 1083.8), (801.0, 1095.7), (802.6, 1107.6), (805.0, 1119.4), (808.3, 1131.0), (812.9, 1142.1),
                   (817.7, 1153.1), (822.3, 1164.2), (825.4, 1172.1)], 1.0)


def forearm_front(ctx, k):
    if k == "bare":
        return _rs(ctx, k, "forearmFront", FA_F, src=ctx.img[k], R=5, width=lambda f: 3.6 - 0.4 * f, smooth=6,
                   c_override=on_guide, ramp=12)
    return _rs(ctx, k, "forearmFrontC", FA_F[:7], src=ctx.img[k], R=5, width=3.6, smooth=6, c_override=on_guide,
               ramp=10)


# ---------------------------------------------------------------- hair tucks behind the arm (H8)
def hair_tuck(ctx, k):
    """The hair lock's outline ran alongside the arm's back line (a doubled line, y 776-846). The lock now tucks
    behind the arm: the 5 px beside the arm line take the hair colour (membrane fill from the hair further left), so
    the arm's line is the only contour there."""
    img = ctx.img[k].astype(np.float32).copy()
    sh = img.shape
    L = luma(img)
    Z, _ = pb.dense_curve(ARM_B)
    out = img.copy()
    hole = np.zeros(sh[:2], bool)
    known = np.zeros(sh[:2], bool)
    for y in range(778, 845):
        i = np.argmin(np.abs(Z[:, 1] - y))
        xc = Z[i, 0]
        xl = int(np.floor(xc - 1.9))       # left edge of the 3.8 px arm line
        for x in range(xl - 5, xl):
            hole[y, x] = True
        for x in range(xl - 12, xl - 6):
            known[y, x] = True
    known &= (L > 135) & ~is_bandlike(img)
    hole &= ~ctx.prot(k)
    return pb.fill_hole(out, hole, known, grain=False)


# ---------------------------------------------------------------- deltoid front: v14's two tapered strokes (lost edge)
DELT_POLY = "808,466;852,466;852,598;812,598"


def deltoid_front(ctx, k):
    """bare: v13/v14a/v14 drew the front of the deltoid as two strokes (shoulder stroke tapering out at y ~500, armpit
    stroke tapering in at y ~534) with a lost edge between; v16 had bridged them into one hard line. v14's strokes
    come back; the pale blue-white streaks v14 had beside the armpit stroke become skin."""
    img = ctx.img[k].astype(np.float32).copy()
    sh = img.shape
    m = pb.pmask(sh, DELT_POLY) & ~ctx.prot(k)
    img[m] = ctx.base[k][m]
    L = luma(img)
    C = chroma(img)
    zone = pb.pmask(sh, "820,536;845,536;845,580;820,580")
    streak = zone & (is_bandlike(img) | ((L > 205) & (C < 60)) | ((img[..., 2] - img[..., 1]) > -8))
    streak &= ~ndi.binary_dilation(L < 120, iterations=1)
    if streak.any():
        known = ndi.binary_dilation(zone, iterations=3) & ~streak & ~ndi.binary_dilation(L < 150, iterations=1)
        known &= ~is_bandlike(img) & (img[..., 0] - img[..., 2] > 40)
        img = pb.fill_hole(img, ndi.binary_dilation(streak, iterations=1) & zone & ~(L < 120), known, grain=False)
    return img


# ---------------------------------------------------------------- gluteal fold: a soft, definite tuck (B5, O)
FOLD = smooth_pts([(659.2, 1241.0), (662.4, 1248.4), (665.8, 1255.9), (669.2, 1263.3), (672.9, 1270.4), (676.9, 1277.4),
                   (681.2, 1284.3), (684.8, 1289.0), (688.0, 1292.6), (690.6, 1295.2), (692.3, 1297.0), (692.9, 1298.6),
                   (692.6, 1300.6), (692.0, 1303.2), (691.6, 1306.5), (691.5, 1312.0), (691.7, 1320.0), (692.1, 1328.0),
                   (692.9, 1336.0), (693.8, 1344.0)], 0.6)
FOLD_BOX = "668,1262;716,1262;716,1342;668,1342"
CREASE_ROOT = [(695.2, 1298.2), (698.0, 1297.6), (701.0, 1297.0), (704.0, 1296.5)]


def gluteal_fold(ctx, k):
    """The buttock's lower curve tucks into the thigh at a soft corner (radius ~2.5 px, line steady at 4 px) where v16
    had smoothed it into an S; v14's fold crease runs on from that corner (its root re-stroked as a taper from the
    outline), so the fold reads again. v14 pixels first (the S and the v16 residue go), then the stroke."""
    img = ctx.img[k].astype(np.float32).copy()
    sh = img.shape
    m = pb.pmask(sh, FOLD_BOX) & ~ctx.prot(k)
    img[m] = ctx.base[k][m]
    out = _rs(ctx, k, "glutealFold", FOLD, src=img, img=img, R=5, width=4.0, smooth=4, c_override=on_guide, ramp=10)
    out, _, _ = pb.stroke(out, CREASE_ROOT, [1.9, 1.6, 1.3, 1.0], (140.0, 84.0, 64.0))
    _rec("foldCreaseRoot", k, CREASE_ROOT, width=[1.9, 1.6, 1.3, 1.0])
    return out


# ---------------------------------------------------------------- nipple: v14's raised nub with its tuck (C6, E)
NIP_BOX = "983,561;1010,561;1010,597;983,597"


def nipple_v14(ctx, k):
    """bare: v16 had flattened the nub at the breast apex into a bevel (and left grey-olive mottling inside the line);
    v14's nub, tuck and areola come back exactly (the band pass leaves the box alone and tapers into it)."""
    img = ctx.img[k].astype(np.float32).copy()
    m = pb.pmask(img.shape, NIP_BOX) & ~ctx.prot(k)
    img[m] = ctx.base[k][m]
    return img
