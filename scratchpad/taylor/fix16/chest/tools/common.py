"""Shared paths, loaders and landmark tables for the fix16 chest job.

Read-only on fix14 / fix15. Everything written goes under fix16/chest/.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CHEST = os.path.abspath(os.path.join(HERE, '..'))                 # fix16/chest
ROOT = os.path.abspath(os.path.join(CHEST, '..', '..'))           # .../taylor
MEASURE = os.path.join(CHEST, 'measure')
F14 = os.path.join(ROOT, 'fix14')
UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'


def v14(view, kind):
    return os.path.join(F14, view, '%s_v14.png' % kind)


def load(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.int32)


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


BG = np.array([202, 202, 202])


def is_bg(a, tol=14):
    return np.abs(a - BG).max(-1) < tol


# --------------------------------------------------------------------------
# Landmarks (y in each view's own pixels; x where it matters).
# 'auto' = found by a script in measure_chest.py, 'eye' = read off 2-3x
# gridded zooms in fix16/chest/look/ (named in 'src'). Tolerance in px.
# --------------------------------------------------------------------------
LANDMARKS = {
    'front': {
        'crown':    dict(y=79, x=815, tol=1, how='auto', src='top ink row of the skull arc, ahoge excluded (look/f_crown.png)'),
        'chin':     dict(y=410, x=800, tol=4, how='eye', src='lowest chin skin, the jaw wedge excluded (look/f_chin.png); face is being rebuilt by fix16/front'),
        'shoulder': dict(y=444, x=615, tol=3, how='eye', src='top of the shoulder arc, outer ink edge (look/f_lsh.png)'),
        'notch':    dict(y=490, x=800, tol=3, how='eye', src='clavicle lines meet (jugular notch) (look/f_neck.png)'),
        'navel':    dict(y=852, x=800, tol=3, how='eye', src='navel cavity centre; ball 823, gem 855 (look/f_navel.png)'),
        'bandaid':  dict(y=1640, x=918, tol=4, how='eye', src='band-aid centre on her left knee (look/f_knee.png)'),
        'crotch':   dict(y=1175, x=800, tol=6, how='eye', src='RULES_V15 4.1'),
        'sole':     dict(y=2401, x=800, tol=1, how='auto', src='last silhouette row'),
    },
    'herleft': {
        'crown':    dict(y=89, x=830, tol=1, how='auto', src='top ink row of the skull arc (look/l_crown.png)'),
        'chin':     dict(y=423, x=745, tol=3, how='eye', src='lowest chin skin (look/l_chin.png)'),
        'shoulder': dict(y=452, x=885, tol=3, how='eye', src='top of the shoulder arc, outer ink edge (look/l_shb.png)'),
        'notch':    dict(y=485, x=805, tol=3, how='eye', src='neck front meets the chest contour (look/l_neck.png)'),
        'navel':    dict(y=890, x=665, tol=3, how='eye', src='navel notch centre; ball 880, gem 898 (look/l_navel.png)'),
        'bandaid':  dict(y=1668, x=800, tol=4, how='eye', src='band-aid centre on the near (her left) knee (look/l_knee.png)'),
        'sole':     dict(y=2381, x=750, tol=1, how='auto', src='last silhouette row'),
    },
    'back': {
        'crown':    dict(y=80, x=850, tol=1, how='eye', src='top ink row of the skull arc, ahoge excluded (look/b_crown.png)'),
        'shoulder': dict(y=447, x=650, tol=3, how='eye', src='top of the shoulder line, outer ink edge (look/b_shb.png)'),
        'knee_crease': dict(y=1693, x=0, tol=8, how='eye', src='RULES_V15 4.1 (1686-1701)'),
        'sole':     dict(y=2407, x=830, tol=1, how='auto', src='last silhouette row'),
    },
}
# her-right = her-left mirrored: x_hr = 1663 - x_hl, y identical (checked:
# the bare chest box is pixel-identical after mirroring).
LANDMARKS['herright'] = {k: dict(v, x=1663 - v['x']) for k, v in LANDMARKS['herleft'].items()}

FRONT_AXIS_X = 800      # front bare chest is mirror-symmetric about x = 800 (x' = 1600 - x)
BACK_AXIS_X = 836       # back: arm outer contours 594 / 1078 at y 650 (RULES_V15 uses 830)


def fit_scale_offset(pairs):
    """Least squares y_ref = s * y + t over (y, y_ref) pairs."""
    y = np.array([p[0] for p in pairs], float)
    r = np.array([p[1] for p in pairs], float)
    A = np.stack([y, np.ones_like(y)], 1)
    (s, t), *_ = np.linalg.lstsq(A, r, rcond=None)
    res = r - (s * y + t)
    return float(s), float(t), [float(v) for v in res]
