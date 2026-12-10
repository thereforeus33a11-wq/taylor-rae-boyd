"""shirt mask of the clothed front (rows ~405-690): S0 = fabric pixels, S1 = fabric + garment-only ink lines."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

BOX = (600, 405, 1110, 690)


def shirt_masks(C):
    x0, y0, x1, y1 = BOX
    H, W = C.shape[:2]
    sub = C[y0:y1, x0:x1]; g = L(C)[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    mx = sub.max(-1); mn = sub.min(-1)
    non = (g >= 100).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(non, connectivity=4)
    white_c = np.zeros_like(non, bool); out_c = np.zeros_like(non, bool)
    for i in range(1, n):
        m = lab == i
        med = np.median(sub[m], 0)
        touch = st[i, 0] == 0 or st[i, 0] + st[i, 2] >= x1 - x0 or st[i, 1] == 0
        neutral = (med.min() > 140) and (med.max() - med.min() < 45) and (med[2] >= med[1] - 6)
        hairy = (med[1] / max(med[0], 1) > 0.74) and med[0] > 150
        if touch and (neutral or hairy):
            out_c |= m
        elif neutral and st[i, 4] >= 6:
            white_c |= m
    red = (R > 100) & (R - G > 85) & (G < 95)
    S0 = white_c | red
    # close internal ink lines (trim/fold/logo), fill holes
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    S0c = cv2.morphologyEx(S0.astype(np.uint8), cv2.MORPH_CLOSE, k).astype(bool)
    ff = (~S0c).astype(np.uint8).copy()
    msk = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, msk, (0, 0), 2)
    S0c |= (ff == 1)
    ink = g < 100
    dout = cv2.distanceTransform((~out_c).astype(np.uint8), cv2.DIST_L2, 5)
    sil = ink & (dout <= 3.6)
    hem = ink & dil(S0c, 5) & ~sil
    S1 = S0c | hem
    full = lambda m: np.pad(m, ((y0, H - y1), (x0, W - x1)))
    fullf = lambda m: np.pad(m, ((y0, H - y1), (x0, W - x1)), constant_values=99)
    return full(S0c), full(S1), full(out_c), full(sil), fullf(dout)


if __name__ == '__main__':
    from PIL import Image
    F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'
    C = load(F + '/work/c_s10.png'); Bm = load(F + '/work/b_s1.png')
    S0, S1, OUT, SIL, DOUT = shirt_masks(C)
    np.save(F + '/work/S1.npy', S1); np.save(F + '/work/OUT.npy', OUT)
    x0, y0, x1, y1 = BOX
    d = np.abs(Bm - C).max(-1)
    v = np.stack([L(C)] * 3, -1) * 0.45
    v[S1] = [255, 130, 130]
    v[(d > 12) & ~S1] = [0, 255, 0]
    v[OUT] *= 0.6
    v[SIL] = [0, 0, 255]
    Image.fromarray(v[y0:y1, x0:x1].astype(np.uint8)).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.NEAREST).save(F + '/z/S1.png')
    print('diff>12 outside S1:', ((d > 12) & ~S1)[y0:y1, x0:x1].sum())
