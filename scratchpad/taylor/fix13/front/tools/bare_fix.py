import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image
from masks import garment_masks, edt_out
from paint import erase, stroke, line_mask, nc_fill
from fix_clothed import poly_mask, INK, INT
ROOT = os.path.join(HERE, '..')
def dil(m, r): return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))).astype(bool)
def ero(m, r): return cv2.erode(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))).astype(bool)
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
M = garment_masks(os.path.join(ROOT, 'work', 'layer12.png'))

def head(B):
    Hd = load(os.path.join(ROOT, 'gen_head', 'reg_nano-banana-pro-edit__0.png'))
    H, W = B.shape[:2]
    m = dil(M['visor'], 26)
    Y, X = np.mgrid[:H, :W]
    face = (Y >= 246) & (X > 690) & (X < 1010)
    m &= ~face
    m |= (Y > 200) & (Y < 250) & (X > 660) & (X < 702)      # visor brim remnant outside the hair on image-left
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)
    a = np.clip((a - 0.15) / 0.7, 0, 1)[..., None]
    return B * (1 - a) + Hd * a


def crotch(B):
    from paint import catmull
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W]
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    gr = G / np.maximum(R, 1)
    skin = (gr > 0.55) & (gr < 0.86) & (R > 175) & (R - Bc > 45)
    L = B.mean(2)
    # 1. erase old lines / gap in the crotch box
    box = (X >= 762) & (X <= 828) & (Y >= 1142) & (Y <= 1212)
    m = box & ~skin
    m |= line_mask(B, (762, 1104, 828, 1145), drop=12) & poly_mask(H, W, [(770, 1104), (790, 1104), (800, 1145), (765, 1145)])
    m |= line_mask(B, (745, 1124, 800, 1160), drop=12) & poly_mask(H, W, [(745, 1124), (760, 1124), (800, 1152), (800, 1162), (770, 1162)])
    m |= line_mask(B, (800, 1130, 828, 1165), drop=12)
    m = dil(m, 1) & (Y <= 1212) & (Y >= 1100)
    valid = skin & ~m & (Y < 1215)
    Bf = nc_fill(B, m, valid=valid, scales=(2, 4, 7, 11, 16, 24))
    B = np.where(m[..., None], Bf, B)
    # light smoothing of the filled area so it has no blotches
    sm = cv2.GaussianBlur(B, (0, 0), 2.5)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None] * 0.8
    B = B * (1 - a) + sm * a
    # 1b. erase the old groin creases entirely (redrawn below as single clean strokes)
    gl = line_mask(B, (698, 1052, 790, 1175), drop=14) & poly_mask(H, W, [(698, 1052), (712, 1052), (790, 1160), (790, 1176), (770, 1176)])
    gr_ = line_mask(B, (800, 1058, 892, 1175), drop=14) & poly_mask(H, W, [(878, 1058), (892, 1060), (818, 1176), (802, 1176)])
    mm = dil(gl | gr_, 1)
    B = np.where(mm[..., None], nc_fill(B, mm, valid=skin & ~mm & ~m), B)
    # 2. thigh gap: two inner-thigh contours converging to a narrow apex, tapered at the top
    left = [(779.6, 1216), (779.3, 1204), (779.8, 1193), (782.0, 1185), (786.5, 1178.5), (792.5, 1174.0), (796.0, 1172.8)]
    right = [(812.3, 1216), (811.9, 1204), (811.2, 1193), (809.4, 1185), (805.6, 1178.8), (800.5, 1175.0), (797.4, 1174.2)]
    PL = catmull(left, 30); PR = catmull(right, 30)
    poly = np.vstack([PL, PR[::-1]])
    gap = np.zeros((H, W), np.uint8); cv2.fillPoly(gap, [np.round(poly * 4).astype(np.int32)], 1, shift=2)
    gap = gap.astype(bool) & (Y <= 1214)
    bgc = np.array((201, 201, 201), np.float32) + np.random.default_rng(5).normal(0, 0.8, (H, W, 1)).astype(np.float32)
    B = np.where(gap[..., None], bgc, B)
    B = stroke(B, [(776.0, 1216), (775.9, 1204), (776.5, 1194), (778.6, 1186)], 4.2, (178, 186, 199), taper=(0.0, 0.8), wmin=0.3)
    B = stroke(B, [(815.9, 1216), (815.4, 1204), (814.6, 1194), (812.6, 1186)], 4.2, (178, 186, 199), taper=(0.0, 0.8), wmin=0.3)
    prof = lambda t: np.clip(1.0 - np.clip((t - 0.55) / 0.45, 0, 1) ** 1.3 * 0.75, 0.25, 1)
    B = stroke(B, left, 4.7, INK, profile=prof)
    B = stroke(B, right, 4.7, INK, profile=prof)
    # 3. groin creases from the hip bones to the inner thigh contour (single tapered strokes)
    B = stroke(B, [(704.0, 1059), (715.5, 1078), (728, 1098), (741.5, 1119), (755.5, 1137), (768.5, 1153), (778.5, 1166), (783.5, 1176)], 2.8, (70, 34, 26), taper=(0.12, 0.35), wmin=0.4)
    B = stroke(B, [(885.0, 1065), (868, 1081), (851, 1097), (836, 1113), (824, 1128), (816, 1144), (811, 1160), (809.0, 1176)], 2.8, (70, 34, 26), taper=(0.12, 0.35), wmin=0.4)
    # 4. simple closed vulva: one short soft line down the centre, meeting the apex
    B = stroke(B, [(796.5, 1140), (796.2, 1152), (796.3, 1164), (796.6, 1173.5)], 2.0, (92, 46, 34), taper=(0.75, 0.0), wmin=0.3)
    return B


def vlines(B):
    """left: the hip V-line runs on as one thin line into the groin crease (old dashed remnant removed);
    right: the groin crease is one unbroken tapered stroke from the side of the hip."""
    H, W = B.shape[:2]
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    sk = (R > 150) & (R - Bc > 40)
    pl = poly_mask(H, W, [(666, 992), (678, 992), (712, 1060), (712, 1068), (700, 1068), (664, 1004)])
    ml = line_mask(B, (660, 990, 716, 1070), drop=6) & pl
    pr = poly_mask(H, W, [(944, 1026), (946, 1036), (892, 1070), (880, 1070), (880, 1060), (930, 1028)])
    mr = line_mask(B, (876, 1022, 950, 1072), drop=6) & pr
    m = ml | mr
    B = erase(B, m, grow=2, valid=sk & ~pl & ~pr, feather=0.7)
    prof = lambda t: np.interp(t, [0, 0.08, 0.35, 0.62, 0.8, 1], [1.7, 1.75, 1.45, 1.9, 2.75, 2.75])
    B = stroke(B, [(664.6, 981), (670.4, 993), (676.5, 1006), (684.5, 1022), (692.5, 1038), (698.8, 1049), (704, 1059), (715.5, 1078), (728, 1098)], 1.0, (68, 33, 25), profile=prof)
    B = stroke(B, [(940.0, 1030), (927, 1038.5), (912, 1048.5), (897, 1058), (885, 1065.5), (874, 1075), (866, 1083)], 2.8, (70, 34, 26), taper=(0.4, 0.0), wmin=0.4)
    return B


def armpits(B):
    """left: remove the scratchy tick strokes above the armpit curve; right: replace the forked loop with
    one breast-side contour and one arm contour meeting in a single apex, plus the short crease above it."""
    H, W = B.shape[:2]
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    sk = (R > 170) & (R - Bc > 35) & (G / np.maximum(R, 1) < 0.86)
    # left ticks
    pl = poly_mask(H, W, [(684, 526), (701, 524), (712, 524), (711.5, 539.5), (705.5, 545.0), (699.5, 550.5), (694, 555.5), (684, 556)])
    ml = line_mask(B, (680, 520, 716, 560), drop=10, maxL=215) & pl
    B = erase(B, ml, grow=1, valid=sk & ~dil(ml, 2), feather=0.6)
    # faint ghosts of the ticks
    ml2 = line_mask(B, (680, 520, 716, 560), drop=4, sigma=5, maxL=225) & ero(pl, 1)
    B = erase(B, ml2, grow=1, valid=sk & ~dil(ml2 | ml, 2), feather=0.8)
    # smooth the upper edge of the left armpit curve where the ticks were attached
    Y, X = np.mgrid[:H, :W]
    xs = np.array([686, 690, 694, 702, 706, 710, 714, 718], float)
    ys = np.array([578.0, 571.0, 564.3, 552.8, 548.3, 544.4, 539.5, 534.6])
    cf = np.polyfit(xs, ys, 2)
    yc = np.polyval(cf, X.astype(np.float32))
    nub = (X >= 692) & (X <= 708) & (Y < yc - 3.4) & (Y > yc - 9) & (B.mean(2) < 200)
    B = erase(B, nub, grow=0, valid=sk & (Y < yc - 5) & ~nub, feather=0.5)
    xx = np.array([684, 688, 692, 696, 700, 704, 708, 712, 716, 719.5, 723])
    off = np.interp(xx, [684, 708, 723], [-1.3, -1.1, -0.2])
    pts = [(x, float(np.polyval(cf, x)) + o) for x, o in zip(xx, off)]
    B = stroke(B, pts, 1.0, (26, 9, 5), profile=lambda t: np.interp(t, [0, 0.12, 0.55, 0.8, 1], [1.2, 3.4, 3.4, 2.0, 0.5]))
    # right armpit: the arm contour splits into two branches just under the apex; remove the inner (left) branch
    Y, X = np.mgrid[:H, :W]
    pr = poly_mask(H, W, [(988.0, 559.5), (992.4, 559.0), (993.0, 572.0), (992.0, 579.0), (988.0, 578.0), (981.5, 569.4), (984.0, 563.5)])
    Lm = B.mean(2)
    valid = ~dil(pr, 1) & sk & (X > 962) & (X < 993) & (Y > 560) & (Y < 612) & (Lm > 175)
    f = nc_fill(B, pr, valid=valid, scales=(2, 4, 7, 11, 16, 24))
    f = cv2.GaussianBlur(f, (0, 0), 1.5)
    a = cv2.GaussianBlur(dil(pr, 1).astype(np.float32), (0, 0), 0.8)[..., None]
    B = B * (1 - a) + f * a
    # clean edges: arm contour up to the apex, breast-side contour curving into the same apex
    B = stroke(B, [(998.5, 600), (997.9, 592), (996.8, 586), (995.7, 582), (995.3, 576), (995.3, 570), (995.2, 564), (994.6, 558), (993.4, 553)],
               4.3, (20, 8, 6), taper=(0.0, 0.2), wmin=3.0)
    B = stroke(B, [(975.5, 598), (976.6, 592), (977.3, 586), (977.6, 578), (978.0, 572), (979.4, 568), (981.0, 565), (984.0, 561.5), (988.0, 558.0), (992.6, 554.0)],
               1.0, (20, 8, 6), profile=lambda t: np.interp(t, [0, 0.3, 0.55, 1], [1.2, 2.6, 3.0, 3.8]))
    return B


def feet(B):
    """remove the light halo the generation left outside the foot outlines and carry the rim light
    down the lit (image-left) side of each foot, tapering out before the toes."""
    import sys as _s
    from ankles import rim_repaint
    H, W = B.shape[:2]
    x0, y0, x1, y1 = 540, 2270, 1080, 2460
    sub = B[y0:y1, x0:x1]
    mx, mn = sub.max(2), sub.min(2); L = sub.mean(2)
    grey = (mx - mn < 14) & (L > 188)
    n, lab = cv2.connectedComponents(grey.astype(np.uint8), connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgc = np.isin(lab, list(border))
    halo = bgc & (L > 204.5)
    halo = cv2.dilate(halo.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & bgc
    good = bgc & ~halo & (L > 194) & (L < 205)
    f = nc_fill(sub, halo, valid=good, scales=(2, 4, 8, 16))
    rng = np.random.default_rng(11)
    f = f + rng.normal(0, 0.8, f.shape[:2])[..., None].astype(np.float32)
    sub = np.where(halo[..., None], f, sub)
    # tighten the soft grey fringe outside the foot outlines to a ~1.5 px antialias like the inked legs
    mx, mn = sub.max(2), sub.min(2); L = sub.mean(2)
    g2 = (mx - mn < 16) & (L > 95)
    n, lab = cv2.connectedComponents(g2.astype(np.uint8), connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    out = np.isin(lab, list(border)) & (y0 + np.arange(y1 - y0)[:, None] > 2296)
    core = (L < 95).astype(np.uint8)
    d = cv2.distanceTransform((1 - core).astype(np.uint8), cv2.DIST_L2, 5)
    bgv = cv2.GaussianBlur(np.where(out[..., None] & (L > 194)[..., None], sub, 0), (0, 0), 6)
    bgw = cv2.GaussianBlur((out & (L > 194)).astype(np.float32), (0, 0), 6)
    bgv = bgv / np.maximum(bgw, 1e-3)[..., None]
    t = np.clip((d - 0.8) / 1.0, 0, 1) * out
    sub = sub * (1 - t[..., None]) + bgv * t[..., None]
    B = B.copy(); B[y0:y1, x0:x1] = sub
    B = rim_repaint(B, 2292, 2370, 578, 630, 'first', 6, 0.6, clear=3, ramp=5)
    B = rim_repaint(B, 2292, 2362, 858, 915, 'first', 3.2, 0.5, clear=2, ramp=5)
    return B


def vneck(B):
    """the tan V of the neckline had a beaded, wobbly lower edge: rebuild it as one smooth crisp edge
    along the inner edge of the shirt collar, with a thin darker tan edge like the other tan lines."""
    from paint import catmull
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W]
    P = np.vstack([catmull([(751.5, 458), (754, 472), (754.5, 482), (757, 489), (763, 494), (771, 499.5), (783, 506.5),
                            (794, 513.5), (805, 521.5), (813.5, 528), (818, 529.6)], 12),
                   catmull([(818, 529.6), (824, 527.8), (836, 523), (852, 516.6), (868, 511.5), (884, 505.6), (900, 499.3),
                            (916, 493), (932, 486.8), (944, 481.5), (952, 476), (958, 467), (962, 456)], 12)[1:]])
    poly = np.vstack([P, [[962, 430], [751.5, 430]]])
    ss = 8
    x0, y0, x1, y1 = 735, 440, 985, 550
    can = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss), np.uint8)
    cv2.fillPoly(can, [np.round((poly - [x0, y0]) * ss).astype(np.int32)], 255)
    a = cv2.resize(can.astype(np.float32) / 255, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    A = np.zeros((H, W), np.float32); A[y0:y1, x0:x1] = a
    inside = A > 0.5
    edge = np.zeros((H, W), np.uint8)
    cv2.polylines(edge, [np.round(P).astype(np.int32)], False, 1)
    dist = cv2.distanceTransform((1 - edge).astype(np.uint8), cv2.DIST_L2, 5)
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    L = B.mean(2)
    skin = (R > 150) & (R - Bc > 28) & (G / np.maximum(R, 1) < 0.92) & (L > 150)
    reg = (dist <= 7) & (Y > 458) & (Y < 545) & (L > 90) & (R - Bc > 12) & (X > 740) & (X < 975)
    tanv = skin & inside & (dist > 7) & (dist < 16)
    palev = skin & ~inside & (dist > 7) & (dist < 16)
    ft = nc_fill(B, reg, valid=tanv, scales=(3, 5, 8, 12, 18))
    fp = nc_fill(B, reg, valid=palev, scales=(3, 5, 8, 12, 18))
    a3 = A[..., None]
    new = fp * (1 - a3) + ft * a3
    # thin darker edge on the tan side
    ed = (np.clip(1 - np.abs(dist - 0.8) / 1.0, 0, 1) * inside * 0.10)[..., None]
    new = new * (1 - ed)
    return np.where(reg[..., None], new, B)


def specks(B):
    """pink remnant of the sleeve trim inside the rim band of the image-left upper arm."""
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W]
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    box = (X >= 646) & (X <= 664) & (Y >= 560) & (Y <= 584)
    pink = box & (R - G > 28) & (Bc > G - 5) & (B.mean(2) > 120)
    pink = dil(pink, 1) & box & (B.mean(2) > 110)
    valid = box & ~pink & (B.mean(2) > 150) & (Bc > R - 10)
    f = nc_fill(B, pink, valid=valid, scales=(1.5, 3, 5))
    return np.where(pink[..., None], f, B)


def areola_l(B):
    """the image-left areola was a narrow upright oval (about 27 x 36 px against 38 x 40 on the other breast):
    re-create it from the other areola, mirrored, at 0.85 x 0.95 of its size for the slight turn of that breast."""
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W].astype(np.float32)
    L = B.mean(2)
    cR = (917.75, 579.24); cL = (726.4, 581.1)
    eR = ((X - cR[0]) / 25.0) ** 2 + ((Y - cR[1]) / 26.0) ** 2
    ringR = (eR > 1.15) & (eR < 2.2) & (L > 170)
    mR = eR <= 1.15
    skinR = nc_fill(B, mR, valid=ringR, scales=(4, 8, 14, 22))
    D = np.where(mR[..., None], B - skinR, 0).astype(np.float32)
    # erase the old left areola
    eL = ((X - cL[0]) / 19.0) ** 2 + ((Y - cL[1]) / 23.0) ** 2
    mL = (eL <= 1.2) & (L > 120)
    ringL = (eL > 1.2) & (eL < 2.4) & (L > 170) & (X > 708)
    skinL = nc_fill(B, mL, valid=ringL, scales=(4, 8, 14, 22))
    skinL = cv2.GaussianBlur(skinL, (0, 0), 2.0)
    a = cv2.GaussianBlur(mL.astype(np.float32), (0, 0), 1.5)[..., None]
    B = B * (1 - a) + skinL * a
    # mirrored, scaled deviation
    sx, sy = 0.85, 0.95
    mapx = (cR[0] - (X - cL[0]) / sx).astype(np.float32)
    mapy = (cR[1] + (Y - cL[1]) / sy).astype(np.float32)
    Dm = cv2.remap(D, mapx, mapy, cv2.INTER_LINEAR, borderValue=0)
    keep = (X > 707)[..., None]          # stay clear of the arm / breast contour
    return B + Dm * keep


C_REF = None   # clothed image (set in main)


def wrist_l(B):
    """the pale glove mark on the image-left wrist had a lumpy upper edge: rebuild it as one smooth crisp edge
    that follows the glove cuff, with the same thin darker tan edge as the other wrist."""
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W].astype(np.float32)
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    skin = (R > 150) & (R - Bc > 28) & (G / np.maximum(R, 1) < 0.92) & (X >= 478) & (X <= 540) & (Y >= 1022) & (Y <= 1080)
    yc = 1042.0 + (X - 490.0) * (19.0 / 41.0)
    reg = skin & (Y > yc - 11) & (Y < yc + 8)
    tan = skin & (Y < yc - 11) & (Y > yc - 24)
    pale = skin & (Y > yc + 8) & (Y < yc + 20)
    ft = nc_fill(B, reg, valid=tan, scales=(3, 6, 10, 16, 24))
    fp = nc_fill(B, reg, valid=pale, scales=(3, 6, 10, 16, 24))
    a = np.clip(Y - yc + 0.5, 0, 1)[..., None]
    new = ft * (1 - a) + fp * a
    edge = np.clip(1 - np.abs(Y - (yc - 0.8)) / 1.0, 0, 1)[..., None] * 0.10
    new = new * (1 - edge)
    return np.where(reg[..., None], new, B)


def halo_all(B):
    """remove light fringes left outside the outline by the generation (wherever the clothed image has none)."""
    C = C_REF
    mx, mn = B.max(2), B.min(2); L = B.mean(2)
    grey = (mx - mn < 14) & (L > 188)
    n, lab, st, _ = cv2.connectedComponentsWithStats(grey.astype(np.uint8), connectivity=4)
    big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 2000]
    bgc = np.isin(lab, big)
    Lc = C.mean(2); greyc = (C.max(2) - C.min(2) < 14)
    halo = bgc & (L > 205.5) & ~(greyc & (Lc > 205.5))
    halo = dil(halo, 1) & bgc & ~(greyc & (Lc > 205.5))
    good = bgc & ~halo & (L > 194) & (L < 205.5)
    f = nc_fill(B, halo, valid=good, scales=(2, 4, 8, 16))
    f = f + np.random.default_rng(12).normal(0, 0.8, f.shape[:2])[..., None].astype(np.float32)
    B = np.where(halo[..., None], f, B)
    # tighten grey fringes outside outlines in generated areas (where the bare differs from the clothed)
    diff = dil(np.abs(B - C).sum(2) > 40, 8)
    g2 = (B.max(2) - B.min(2) < 16) & (B.mean(2) > 95)
    n, lab, st, _ = cv2.connectedComponentsWithStats(g2.astype(np.uint8), connectivity=4)
    big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 2000]
    out = np.isin(lab, big) & diff
    core = (B.mean(2) < 95).astype(np.uint8)
    d = cv2.distanceTransform((1 - core).astype(np.uint8), cv2.DIST_L2, 5)
    okbg = np.isin(lab, big) & (B.mean(2) > 194) & (B.mean(2) < 206)
    bgv = cv2.GaussianBlur(np.where(okbg[..., None], B, 0), (0, 0), 6)
    bgw = cv2.GaussianBlur(okbg.astype(np.float32), (0, 0), 6)
    bgv = bgv / np.maximum(bgw, 1e-3)[..., None]
    t = (np.clip((d - 0.8) / 1.0, 0, 1) * out * (bgw > 0.05))[..., None]
    return B * (1 - t) + bgv * t


if __name__ == '__main__':
    B = load(sys.argv[1])
    C_REF = load(os.path.join(ROOT, 'work', 'c_f2.png'))
    for f in [head, crotch, vlines, armpits, feet, wrist_l, vneck, specks, areola_l, halo_all]:
        B = f(B)
    Image.fromarray(np.clip(B, 0, 255).astype(np.uint8)).save(sys.argv[2])
