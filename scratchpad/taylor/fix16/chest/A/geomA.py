"""Artist A geometry for the fix16 front chest (v14 frame, front px, left half; mirror x' = 1600 - x).

All curves are functions of x for the image-left breast (her right). The right breast is the mirror.
Conventions: hem 'top'/'bot' = subpixel 50 % luminance crossing (shirt->ink, ink->skin), as measured
by measure14.py. The measure step's integer convention (first ink row) is about +1 on the top edge.
"""
import json
import os

import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TARGET = json.load(open(os.path.join(ROOT, 'fix16', 'chest', 'measure', 'target.json')))
G14 = json.load(open(os.path.join(HERE, 'work', 'geom14.json')))


def smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _interp(key):
    xs = np.array(G14[key]['x'], float)
    ys = np.array(G14[key]['y'], float)
    return lambda x: np.interp(x, xs, ys)


e14t = _interp('top')      # v14 hem top edge
e14b = _interp('bot')      # v14 hem bottom edge
t14 = _interp('tan_c')     # v14 strip -> tan line (clothed == bare within 0.5 px)

_tt = np.array(TARGET['hem']['top_edge'], float)
_target_top = PchipInterpolator(_tt[:, 0], _tt[:, 1])

X_KEEP = 676.0     # lateral of this the hem, strip and tan line stay exactly v14
X_FULL = 724.0     # medial of this the hem follows the target; cubic Hermite in between


def mirror_x(x):
    x = np.asarray(x, float)
    return np.where(x > 800, 1600 - x, x)


def _hermite(x, xa, ya, ma, xb, yb, mb):
    h = xb - xa
    t = np.clip((x - xa) / h, 0, 1)
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1
    h10 = t ** 3 - 2 * t ** 2 + t
    h01 = -2 * t ** 3 + 3 * t ** 2
    h11 = t ** 3 - t ** 2
    return h00 * ya + h10 * h * ma + h01 * yb + h11 * h * mb


_ya, _ma = float(e14t(X_KEEP)), float((e14t(X_KEEP + 1) - e14t(X_KEEP - 1)) / 2)
_yb, _mb = float(_target_top(X_FULL) - 1.0), float((_target_top(X_FULL + 1) - _target_top(X_FULL - 1)) / 2)


def e16t(x):
    """new hem top edge (subpixel 50 % crossing). v14 lateral of X_KEEP, target - 1 medial of X_FULL
    (the -1 converts the measure step's first-ink-row convention), C1 cubic Hermite in between."""
    xl = mirror_x(x)
    mid = _hermite(xl, X_KEEP, _ya, _ma, X_FULL, _yb, _mb)
    base = np.where(xl <= X_KEEP, e14t(xl), np.where(xl >= X_FULL, _target_top(xl) - 1.0, mid))
    return base + vdip(xl)


V_DIP = 2.5        # extra soft V at the centre (v14 and OG p3 have a V; target dip 4 px -> 6.5 px)
V_HALF = 26.0


def vdip(xl):
    t = np.clip(1 - np.abs(np.asarray(xl, float) - 800.0) / V_HALF, 0, 1)
    return V_DIP * t ** 1.6


def dy(x):
    xl = mirror_x(x)
    return e16t(xl) - e14t(xl)


def thick14(x):
    xl = mirror_x(x)
    return e14b(xl) - e14t(xl)


def e16b(x):
    xl = mirror_x(x)
    return e16t(xl) + thick14(xl)


def strip14(x):
    xl = mirror_x(x)
    return t14(xl) - e14b(xl)


def t16(x):
    """new bare tan line = new strip lower edge (clothed and bare)."""
    xl = mirror_x(x)
    return np.where(xl < 660, t14(np.maximum(xl, 660)), e16b(xl) + strip14(xl))


# ---------------------------------------------------------------------------------------------
# Lower contour (fold) ink, left breast. Starts on the kept v14 lateral line (y 588-604), then the
# fuller target lower pole, lowest point y 651.2 at x ~718, medial taper end (782.8, 615.0).
# ---------------------------------------------------------------------------------------------
LAT14 = np.array(G14['lateral_ink_bare'], float)      # y, x, width
_lat_x = lambda y: np.interp(y, LAT14[:, 0], LAT14[:, 1])
_lat_w = lambda y: np.interp(y, LAT14[:, 0], LAT14[:, 2])

JOIN_Y0 = 606.0    # new stroke starts here, on top of the v14 line
CUT_Y = 626.0      # v14 ink below this row is removed (inpainted); above it is kept

_new_pts = [
    # on the v14 line (subpixel centroid) for a seamless join; the lateral side is not moved
    (float(_lat_x(606)), 606.0), (float(_lat_x(612)), 612.0), (float(_lat_x(618)), 618.0),
    (float(_lat_x(624)), 624.0), (668.5, 630.6), (672.1, 635.1),
    # deeper, rounder lower pole (target fold 651, lowest at x ~718)
    (676.3, 638.7), (680.8, 641.7), (686.1, 644.6), (692.6, 647.4), (700.0, 649.5),
    (708.0, 650.8), (716.0, 651.3), (724.0, 651.3), (732.0, 650.6), (740.0, 649.35), (748.3, 647.2),
    (755.8, 644.3), (762.5, 640.6), (768.5, 636.2), (773.4, 631.0), (777.0, 626.3),
    (779.7, 621.8),
]
_new_w = [
    float(_lat_w(606)), float(_lat_w(612)), float(_lat_w(618)), float(_lat_w(624)), 3.05, 3.20,
    3.32, 3.40, 3.44, 3.42, 3.35,
    3.22, 3.08, 2.95, 2.80, 2.64, 2.45,
    2.22, 1.98, 1.66, 1.20, 0.70,
    0.12,
]
MOUND_C = (720.0, 593.0)


def dense_path(pts, widths, step=0.2):
    P = np.array(pts, float)
    seg = np.hypot(*np.diff(P, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    cx = CubicSpline(s, P[:, 0], bc_type='natural')
    cy = CubicSpline(s, P[:, 1], bc_type='natural')
    ss = np.arange(0, s[-1] + 1e-9, step)
    W = np.interp(ss, s, widths)
    return np.stack([cx(ss), cy(ss)], 1), W, ss


INK_PATH, INK_W, INK_S = dense_path(_new_pts, _new_w)

# shading contour = v14 lateral line from y 562 + the new path (for distance / shading only)
_ext = [(float(_lat_x(y)), float(y)) for y in range(562, 606, 4)]
SHADE_PATH, _sw, SHADE_S = dense_path(_ext + _new_pts, [1.0] * (len(_ext) + len(_new_pts)))


def fold_y(x):
    """y of the new contour ink centre for a column on the lower half (x 672-781)."""
    P = INK_PATH
    lower = P[P[:, 1] > 625]
    order = np.argsort(lower[:, 0])
    return np.interp(x, lower[order, 0], lower[order, 1])


def summary():
    lo = INK_PATH[np.argmax(INK_PATH[:, 1])]
    return dict(fold_lowest=[round(float(lo[0]), 1), round(float(lo[1]), 2)],
                hem_top_apex=round(float(e16t(709)), 2), hem_bot_apex=round(float(e16b(709)), 2),
                tan_apex=round(float(t16(709)), 2), lateral_x_593=round(float(_lat_x(593)), 2),
                medial_end=[round(float(INK_PATH[-1, 0]), 1), round(float(INK_PATH[-1, 1]), 1)])


if __name__ == '__main__':
    print(summary())
    for x in range(690, 801, 10):
        print(x, 'top %.1f->%.1f  bot %.1f->%.1f  tan %.1f->%.1f  dy %.1f' % (
            e14t(x), e16t(x), e14b(x), e16b(x), t14(x), t16(x), dy(x)))
