"""New face outline geometry (square-on, mirror-symmetric about x = 800).
Half-widths (axis to the skin-side edge of the outline) come from the Measure
step's target_outline.csv (half_target), i.e. the mean of v14's two sides.
"""
import os, csv
import numpy as np
from scipy.interpolate import PchipInterpolator
from common import FRONT, AXIS

_rows = list(csv.DictReader(open(os.path.join(FRONT, 'measure', 'target_outline.csv'))))
_Y = [float(r['y_target']) for r in _rows]
_Hh = [float(r['half_target']) for r in _rows]
# extend upward (cheek edge runs on under the hair at eye level)
_Y = [262.0, 276.0] + _Y
_Hh = [86.0, 86.0] + _Hh
CHIN_Y = 405.4           # lowest point of the skin-side chin edge
CHIN_FLAT = 6.0          # half-width of the blunt chin bottom
# finish: from the last csv row (404.2, 6.7) to a blunt bottom
_Y += [405.0]
_Hh += [CHIN_FLAT]
_half = PchipInterpolator(np.array(_Y), np.array(_Hh))
Y_TOP = 262.0
NECK_HALF = 43.5         # neck skin-side edges at 756.5 / 843.5


def half(y):
    return _half(np.clip(y, Y_TOP, 405.0))


def skin_edge(side, y0=Y_TOP, step=0.25):
    """Polyline (x, y) of the skin-side edge, top to bottom, ending with the
    flat chin bottom at the axis. side = -1 (image-left) or +1 (image-right)."""
    ys = np.arange(y0, 405.0 + 1e-6, step)
    xs = AXIS + side * half(ys)
    pts = list(zip(xs, ys))
    # blunt chin: round off to the axis at CHIN_Y
    t = np.linspace(0, 1, 12)[1:]
    x_end, y_end = pts[-1]
    for u in t:
        pts.append((x_end + (AXIS - x_end) * u, y_end + (CHIN_Y - y_end) * np.sin(u * np.pi / 2)))
    return np.array(pts)


def neck_junction():
    """y where the jaw skin edge meets the neck lines (half = 43.5)."""
    ys = np.arange(350, 405, 0.01)
    return float(ys[np.argmin(np.abs(half(ys) - NECK_HALF))])


V_TIP_Y = 414.0           # lowest point of the black under-chin V


def v_lower(side):
    """Lower boundary of the black under-chin V, from the neck line to the tip."""
    yj = neck_junction() + 1.2
    return np.array([(AXIS + side * NECK_HALF, yj), (AXIS, V_TIP_Y)])
