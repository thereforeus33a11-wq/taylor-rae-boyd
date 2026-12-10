import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'
C = load(F+'/work/c_s1.png')
H, W = C.shape[:2]
def near(pts, r):
    return stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in pts], lambda t: np.full_like(t, 2 * r)) > 0.01
def classes(C):
    g = L(C); R, G, B = C[..., 0], C[..., 1], C[..., 2]
    gr = G / np.maximum(R, 1)
    skin = (R > 150) & (gr > 0.5) & (gr < 0.76) & (R - B > 45)
    rim = (B > R + 3) & (g > 150)
    return g, skin, rim
g, skin, rim = classes(C)
def bandaid_mask(C):
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    gr = G / np.maximum(R, 1)
    m = (gr > 0.78) & (gr < 0.97) & (R > 50)
    box = np.zeros(m.shape, bool); box[1570:1720, 860:1000] = True
    m &= box
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    big = max(cnts, key=cv2.contourArea)
    out = np.zeros(m.shape, np.uint8); cv2.drawContours(out, [big], -1, 1, -1)
    return out.astype(bool)
BAND = bandaid_mask(C)
CORIG = C.copy()
print('bandaid px', BAND.sum())
# --- her left knee (image-right), inner side
crease_old = [(857.5, 1606), (861.0, 1630), (866.0, 1656), (870.5, 1676), (876.0, 1700), (880.0, 1710), (886.0, 1722), (891.0, 1737), (895.5, 1753)]
zone = near(crease_old, 5.5)
# local skin reference: heavy median of skin pixels
ref = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 15).astype(np.float32)
gr = C[..., 1] / np.maximum(C[..., 0], 1)
m = zone & ~rim & (g < ref - 6) & (gr < 0.8) & ~BAND
C = erase(C, m, grow=1, valid=near(crease_old, 13) & skin & ~dil(m, 1) & ~BAND & ~rim, feather=0.6)
g, skin, rim = classes(C)
# outline: vector redraw of the inner knee contour 1566-1836 (one clean line + one clean rim band)
ctrl = [(1566, None), (1590, 842.4), (1610, 842.1), (1625, 842.7), (1640, 844.2), (1650, 846.0), (1660, 848.4), (1680, 854.4),
        (1700, 861.2), (1715, 865.9), (1730, 868.6), (1745, 870.3), (1760, 871.6), (1780, 873.0), (1800, 874.1), (1820, 875.8), (1836, None)]
mm = measure_line(C, 1560, 1842, 828, 885, 'first')
ctrl = [(y, x if x is not None else np.mean([mm[k][0] for k in mm if abs(k - y) <= 2])) for y, x in ctrl]
pts = [(x + 0.5, y + 0.5) for y, x in ctrl]
pts = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])] + pts + [(2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])]
ty = np.array([p[1] for p in pts]); tmin, tmax = ty.min(), ty.max()
def yfun(f):   # approx: arclength fraction -> y (curve is near-vertical)
    return tmin + f * (tmax - tmin)
wfun = lambda f: np.interp(yfun(f), [1566, 1600, 1640, 1680, 1710, 1740, 1770, 1800, 1836], [4.2, 4.5, 4.8, 5.3, 5.3, 5.0, 4.6, 4.7, 5.3])
rwfun = lambda f: np.interp(yfun(f), [1566, 1580, 1610, 1630, 1660, 1690, 1715, 1745, 1770, 1836], [4.0, 5.0, 8.0, 10.0, 10.0, 8.0, 7.5, 10.0, 11.0, 11.0])
box = (826, 1556, 900, 1846)
sd1, tp1, _ = curve_field(pts, box, ss=1)
sd1 = -sd1
SD = np.full((H, W), -99.0, np.float32); SD[box[1]:box[3], box[0]:box[2]] = sd1
TP = np.zeros((H, W), np.float32); TP[box[1]:box[3], box[0]:box[2]] = tp1
lim = wfun(TP) / 2 + rwfun(TP) + 4.0
zone = (SD > -9) & (SD < lim)
zone[:1566] = False; zone[1836:] = False
deep = (SD >= lim) & (SD < lim + 10) & skin & ~BAND
skin_img = nc_fill(C, zone | ~deep, valid=deep)
reg = zone.astype(np.float32) * (~BAND)
yy = np.arange(H)[:, None]
ramp = np.clip(np.minimum(yy - 1566, 1836 - yy) / 14.0, 0, 1)
reg = reg * ramp
C, _, _ = edge_render(C, pts, -1, wfun, rwfun, box, reg, skin_img=skin_img,
                      rim_cols=((196, 220, 232), (171, 175, 186), (204, 214, 222)), soft=0.35)
g, skin, rim = classes(C)
crease = [(857.8, 1610), (861.2, 1631), (865.6, 1655), (870.2, 1676), (874.8, 1694), (879.6, 1709), (885.4, 1723), (890.8, 1738), (895.0, 1751)]
cov = stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in crease], taper(2.6, 0.22, 0.28, 0.35))
g, skin, rim = classes(C)
ref = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 7).astype(np.float32)
m4 = near(crease_old, 8) & ~near(crease, 2.0) & skin & ~dil(rim, 1) & ~dil(BAND, 1) & (g < ref - 8)
C = erase(C, m4, grow=1, valid=near(crease_old, 13) & skin & ~dil(m4, 1) & ~BAND & ~rim & ~near(crease, 2.0), feather=0.5)
print('m4', m4.sum())
C = paint(C, cov, INK)
C[BAND] = CORIG[BAND]
# --- her left knee, small outer stroke: specks around it
C, m1 = despeck(C, (936, 1640, 968, 1712), thr=7, k=9)
# --- her right knee (image-left): faint specks next to the knee stroke (skin only, not the rim band)
st = [(631.5, 1606), (634.0, 1625), (637.2, 1645), (640.6, 1665), (644.6, 1688), (648.8, 1708), (651.0, 1722)]
g, skin, rim = classes(C)
corr = near(st, 7) & ~near(st, 2.2) & skin & ~dil(rim, 1)
ref = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 9).astype(np.float32)
m2 = corr & (np.abs(g - ref) > 5)
C = erase(C, m2, grow=1, valid=skin & ~dil(m2, 1) & ~near(st, 2.2) & ~dil(rim, 1), feather=0.6)
save(C, F+'/work/c_s2.png')
print(m.sum(), m1.sum(), m2.sum())
