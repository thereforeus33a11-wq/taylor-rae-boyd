"""Band width of the visible pale (or MED) strip beside each garment edge in a CLOTHED image.
usage: python3 bandwidth.py <view> x0 y0 x1 y1 [step]
For every tan-line point (a clothed pale pixel touching a tan pixel) inside the box, prints its distance to
the nearest garment pixel (garment = not skin, not background, not ink-free grey), grouped by x.
"""
import sys
import numpy as np
import cv2
from measure_v14 import ld, FILES
from probe import classes


def garment(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    blue = b > r - 5                      # denim, light-blue cuff, white fray, grey shirt shadow
    white = (r > 225) & (g > 225) & (b > 225)
    redtrim = (r > 140) & (g < 90) & (b < 90)
    m = (blue | white | redtrim | (lum < 70)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 60   # drop freckle-sized specks
    return keep[lab]


def main(view, box, step=10):
    c = ld(FILES[view][0])
    cb = cv2.medianBlur(c.astype(np.uint8), 7).astype(float)   # removes freckles before classifying
    pale, tan, ink, fg = classes(cb)
    gm = garment(c)
    x0, y0, x1, y1 = box
    dist = cv2.distanceTransform((~gm).astype(np.uint8), cv2.DIST_L2, 5)
    k = np.ones((3, 3), np.uint8)
    edge = pale & (cv2.dilate(tan.astype(np.uint8), k) > 0)
    sel = np.zeros_like(edge); sel[y0:y1, x0:x1] = True
    ys, xs = np.where(edge & sel)
    for xb in range(x0, x1, step):
        m = (xs >= xb) & (xs < xb + step)
        if m.sum() < 2:
            continue
        d = dist[ys[m], xs[m]]
        print(f'{view} x {xb}-{xb+step}: line y {int(np.median(ys[m]))} width med {np.median(d):.1f} '
              f'min {d.min():.1f} max {d.max():.1f} n {m.sum()}')


if __name__ == '__main__':
    main(sys.argv[1], tuple(int(v) for v in sys.argv[2:6]), int(sys.argv[6]) if len(sys.argv) > 6 else 10)
