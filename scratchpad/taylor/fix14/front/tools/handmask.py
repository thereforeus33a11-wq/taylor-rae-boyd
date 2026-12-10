import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *


def hand_masks(c):
    """masks of a clothed hand crop: OUT (background touching the border), GF (glove fabric), GFP (glove footprint,
    filled, incl. its edge ink), TI (true black ink), SK (bare skin), dout (distance to OUT)."""
    H, W = c.shape[:2]
    R, G, B = c[..., 0], c[..., 1], c[..., 2]
    gc = L(c)
    non = (gc >= 120) & (np.abs(R - B) < 16) & (np.abs(R - G) < 16)
    n, lab, st, _ = cv2.connectedComponentsWithStats(non.astype(np.uint8), connectivity=4)
    OUT = np.zeros((H, W), bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if (x == 0 or y == 0 or x + w >= W or y + h >= H) and a > 50: OUT |= lab == i
    gr = G / np.maximum(R, 1)
    GF = (gr < 0.56) & (R > 45) & (R - G > 30)
    TI = (R < 62) & (gc < 52)
    SK = (gr >= 0.56) & (R > 100) & (B < G + 8) & (R - B > 30) & ~OUT
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    g = cv2.morphologyEx(GF.astype(np.uint8), cv2.MORPH_CLOSE, k)
    ff = g.copy(); msk = np.zeros((H + 2, W + 2), np.uint8)
    for sx, sy in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
        if ff[sy, sx] == 0: cv2.floodFill(ff, msk, (sx, sy), 2)
    GFF = (ff != 2)          # filled glove
    dout = cv2.distanceTransform((~OUT).astype(np.uint8), cv2.DIST_L2, 5)
    return dict(OUT=OUT, GF=GF, GFF=GFF, TI=TI, SK=SK, dout=dout)


if __name__ == '__main__':
    F = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); outp = sys.argv[6]
    C = load(F)
    c = C[y0:y1, x0:x1]
    M = hand_masks(c)
    o = np.full(c.shape, 255, np.uint8)
    o[M['OUT']] = (200, 200, 230)
    o[M['GFF']] = (255, 200, 200)
    o[M['GF']] = (230, 60, 60)
    o[M['SK']] = (240, 200, 150)
    o[M['TI']] = (0, 0, 0)
    from PIL import Image
    Image.fromarray(o).resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.NEAREST).save(outp)
