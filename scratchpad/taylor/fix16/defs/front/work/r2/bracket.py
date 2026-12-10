"""Smooth bracket (oblique + hip-V top) for the front hip V, fix round 2.
One curve x(y) with continuous tangent: least-squares smoothness (2nd and 3rd differences) with
strong attraction to v14's own V line where it has ink (y >= 923), weak attraction to the flank
tone edge for the oblique part. Returns points for the left side; the right side is the mirror
about x = 800 (v14's torso is mirror-symmetric there)."""
import numpy as np


def bracket_left(V, y0=874.0, y1=990.0, tone=((875, 668.0), (890, 665.5), (905, 663.6))):
    V = np.asarray(V, float)
    ys = np.arange(y0, y1 + 1e-9, 1.0)
    n = len(ys)
    Vx = np.interp(ys, V[:, 1], V[:, 0])
    rows, rhs = [], []
    # smoothness: 2nd and 3rd differences
    lam2, lam3 = 30.0, 60.0
    for i in range(1, n - 1):
        r = np.zeros(n); r[i - 1], r[i], r[i + 1] = 1, -2, 1
        rows.append(lam2 * r); rhs.append(0.0)
    for i in range(1, n - 2):
        r = np.zeros(n); r[i - 1], r[i], r[i + 1], r[i + 2] = -1, 3, -3, 1
        rows.append(lam3 * r); rhs.append(0.0)
    # data: v14's V line (ink from y 923)
    for i, y in enumerate(ys):
        if y >= 923:
            w = 0.8 if y < 928 else (2.0 if y < 935 else 25.0)
            r = np.zeros(n); r[i] = w
            rows.append(r); rhs.append(w * Vx[i])
    # weak: flank tone edge for the oblique
    for (yt, xt) in tone:
        i = int(round(yt - y0))
        w = 0.6
        r = np.zeros(n); r[i] = w
        rows.append(r); rhs.append(w * xt)
    A = np.array(rows); b = np.array(rhs)
    x = np.linalg.lstsq(A, b, rcond=None)[0]
    return ys, x, Vx


if __name__ == '__main__':
    import sys, json
    sys.path.insert(0, '..')
    import build_strokes as bs
    from ridge import load_L, darkness
    a, L = load_L(bs.BASE['bare'])
    D = darkness(L, 9)
    V = bs.traced(D, bs.CENSUS['hipV_L'], every=1)
    ys, x, Vx = bracket_left(V)
    th = np.degrees(np.arctan(np.gradient(x, ys)))
    for y, xx, vx, t in zip(ys, x, Vx, th):
        if int(y) % 3 == 0:
            print('%d x %.2f V %.2f d %+.2f theta %+.1f' % (y, xx, vx, xx - vx if y >= 923 else 0, t))
    dth = np.gradient(th, ys)
    print('max turn rate deg/px', np.abs(dth).max(), 'at y', ys[np.abs(dth).argmax()])
