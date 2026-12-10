import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
from paint import erase, stroke, line_mask, nc_fill
from patchops import disk
INK = (24, 6, 4)

def poly_mask(H, W, pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)

def capsule(H, W, p, q, r):
    Y, X = np.mgrid[:H, :W].astype(np.float32); p = np.array(p, np.float32); q = np.array(q, np.float32); d = q - p
    u = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(X - p[0] - u * d[0], Y - p[1] - u * d[1]) <= r
BAND_P, BAND_Q, BAND_R = (877, 1673), (957, 1601), 18.5
INT = (61, 28, 19)   # interior line brown

def knees(C):
    H, W = C.shape[:2]
    BA = capsule(H, W, BAND_P, BAND_Q, BAND_R)
    orig = C.copy()
    # her right knee (image-left): erase both strokes on the outer side, redraw one clean stroke
    m = line_mask(C, (622, 1595, 668, 1755), drop=10) & poly_mask(H, W, [(624, 1598), (642, 1598), (668, 1752), (648, 1756)])
    C = erase(C, m, grow=1)
    C = stroke(C, [(632, 1610), (639, 1655), (647, 1695), (653, 1728)], 2.6, INK, taper=(0.55, 0.3))
    # her left knee (image-right): inner double stroke and outer hatch
    m = line_mask(C, (856, 1598, 906, 1768), drop=10) & poly_mask(H, W, [(860, 1598), (876, 1598), (906, 1768), (886, 1762), (868, 1700)])
    BAg = cv2.dilate(BA.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    C = erase(C, m & ~BAg, grow=1, valid=~BAg)
    m2 = line_mask(C, (864, 1683, 884, 1712), drop=4) & ~BAg & poly_mask(H, W, [(864, 1683), (884, 1683), (884, 1712), (872, 1712)])
    C = erase(C, m2, grow=1, valid=~BAg)
    C = stroke(C, [(873, 1686), (881, 1712), (890, 1736), (898, 1755)], 2.6, INK, taper=(0.15, 0.45))
    m = line_mask(C, (930, 1625, 972, 1730), drop=8) & ~BAg
    C = erase(C, m, grow=1, valid=~BAg)
    C = stroke(C, [(954, 1650), (949, 1678), (943, 1708)], 2.0, INT, taper=(0.4, 0.5))
    # pink blotch above the band-aid
    blob = disk(H, W, 912, 1609, 11) & ((C[..., 0] - C[..., 1]) > 62) & ~BAg
    C = erase(C, blob, grow=3, feather=2.0, valid=~BAg)
    # restore the band-aid exactly
    C[BA] = orig[BA]
    return C

def elbow_r(C):
    m = line_mask(C, (1050, 755, 1092, 828), drop=10)
    C = erase(C, m, grow=1)
    return stroke(C, [(1082, 768), (1077, 792), (1072, 816)], 2.0, INT, taper=(0.45, 0.45))

def thigh_blotch(C):
    H, W = C.shape[:2]
    sub = C[1335:1395, 876:900]
    red = (C[..., 0] - C[..., 1])
    m = np.zeros((H, W), bool); m[1340:1392, 878:898] = True
    m &= red > 68
    return erase(C, m, grow=3, feather=2.5)

def fingers_l(C):
    # one continuous line separating the ring finger (in front) from the middle finger, ending in the ring fingertip contour
    H, W = C.shape[:2]
    m = line_mask(C, (424, 1204, 442, 1252), drop=12) & poly_mask(H, W, [(434, 1204), (441, 1204), (432, 1244), (428, 1252), (424, 1252), (426, 1238)])
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    skin = (R > 150) & (R - B > 50)
    C = erase(C, m, grow=1, valid=skin & ~m, feather=0.6)
    return stroke(C, [(437.5, 1202), (434, 1220), (430.5, 1238), (427, 1250), (421, 1261)], 2.3, (16, 8, 8), taper=(0.0, 0.1), wmin=1.8)

def waist_rim_l(C):
    from ankles import rim_repaint
    return rim_repaint(C, 925, 992, 596, 652, 'first', 10, 8, cols=((197, 225, 241), (190, 211, 231), (204, 192, 196)), ramp=8, clear=8, pick='last')

def vline_l(C):
    H, W = C.shape[:2]
    poly = poly_mask(H, W, [(649, 956), (661, 956), (681, 1000), (682, 1013), (674, 1013), (666, 1000)])
    m = line_mask(C, (646, 955, 684, 1014), drop=5) & poly
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    sk = (R > 150) & (R - B > 50) & ~poly
    C = erase(C, m, grow=2, valid=sk, feather=0.7)
    return stroke(C, [(655, 961), (661, 974), (667, 986), (673, 998.5)], 1.9, INT, taper=(0.6, 0.15), wmin=0.4)

def waist_band_smooth(C):
    from masks import garment_masks, pale_bands
    M = garment_masks(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'layer12.png'))
    H, W = C.shape[:2]
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    gr = G / np.maximum(R, 1); br = B / np.maximum(R, 1)
    cand = (gr > 0.74) & (gr < 0.9) & (br > 0.58) & (br < 0.78) & (R > 180)
    from masks import edt_out, label
    near = edt_out(M['shorts']) <= 30
    lab, n = label(cand & near)
    seed = cv2.dilate(M['shorts'].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & cand
    keep = np.unique(lab[seed]); keep = keep[keep > 0]
    pb = np.isin(lab, keep)
    reg = np.zeros((H, W), bool); reg[960:1045, 560:1060] = True
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    tuft = (G / np.maximum(R, 1) > 0.84) & (R > 200)
    tb_ = np.zeros((H, W), bool); tb_[985:1045, 728:852] = True; tuft &= tb_
    tuft = cv2.dilate(tuft.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    m = pb & reg & ~tuft
    mi = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)   # keep the 1px edge as is
    v = m.astype(np.float32)
    k = cv2.getGaussianKernel(41, 9).T
    num = cv2.filter2D(C * v[..., None], -1, k); den = cv2.filter2D(v, -1, k)
    sm = num / np.maximum(den, 1e-6)[..., None]
    out = C.copy(); out[mi] = sm[mi]
    return out

ALL = [knees, elbow_r, thigh_blotch, fingers_l, waist_rim_l, vline_l, waist_band_smooth]
if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    C = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    for f in ALL: C = f(C)
    Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).save(dst)
