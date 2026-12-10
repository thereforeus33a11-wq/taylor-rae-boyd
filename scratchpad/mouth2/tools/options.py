"""M1-M4 geometry (from mouth/PLAN.md) and the repaint step of each option."""
import numpy as np
import mouthlib as M


def pw(pts):
    """piecewise-linear function of u (or x) from [(u, v), ...]"""
    p = np.array(pts, float)
    return lambda u: np.interp(u, p[:, 0], p[:, 1])


def bump(xa, xb, ramp, h):
    """0 at xa and xb, h on the flat middle, cosine ramps of `ramp` px."""
    def f(x):
        x = np.asarray(x, float)
        a = np.clip((x - xa) / ramp, 0, 1); b = np.clip((xb - x) / ramp, 0, 1)
        return h * (0.5 - 0.5 * np.cos(np.pi * a)) * (0.5 - 0.5 * np.cos(np.pi * b))
    return f


OPT = {
    'M1': dict(
        name='smug',
        line=[(819.5, 460.5), (830, 459.0), (841, 458.0), (852, 457.5), (858, 455.5), (862, 453.3), (865, 451.5)],
        sU=pw([(0, 1), (0.6, 1), (0.85, 0.62), (1, 0.6)]),
        sD=pw([(0, 1), (0.45, 1), (0.71, 0.52), (0.85, 0.6), (1, 0.6)]),
        bites={'R': (0, 0), 'L': (2, -4)},
    ),
    'M2': dict(
        name='stuck-up',
        line=[(820.5, 461.4), (830, 460.2), (841, 459.0), (852, 457.9), (858, 457.2), (861.5, 455.8), (864, 453.5)],
        sU=pw([(0, 0.92), (0.8, 0.92), (1, 0.8)]),
        sD=pw([(0, 0.62), (0.5, 0.58), (0.8, 0.57), (1, 0.6)]),
        bites={'R': (0, 0), 'L': (1, -1)},
    ),
    'M3': dict(
        name='bitchy sneer',
        line=[(820, 461.0), (830, 459.6), (841, 458.3), (848, 457.4), (852, 455.5), (856, 455.3), (860, 455.2), (864, 454.0)],
        sU=pw([(0, 1), (0.6, 1), (0.75, 1.05), (0.9, 1.0), (1, 1)]),
        sD=pw([(0, 1), (0.5, 1), (0.72, 0.85), (0.87, 0.86), (1, 0.8)]),
        bites={'R': (0, 0), 'L': (1, -2)},
    ),
    'M4': dict(
        name='taunting',
        line=[(819.5, 461.0), (830, 459.0), (841, 456.5), (852, 456.0), (858, 455.0), (862, 453.8), (865, 452.5)],
        sU=pw([(0, 1), (1, 1)]),
        sD=pw([(0, 1), (0.25, 0.85), (0.45, 0.75), (0.75, 0.9), (0.92, 0.78), (1, 0.75)]),
        gap=bump(828.0, 856.0, 7.0, 3.0),
        bites={'R': (0, 1), 'L': (2, -3)},
    ),
}

CORE = M.hexc('#3A0303')
AA = M.hexc('#975455')
CREASE = M.hexc('#C98A86')
LOWER = M.hexc('#D88989')
SEAM = M.hexc('#8A4446')


def post_M1(f, g, info):
    # dark stroke runs on into the curl: soft under-band then the core, tapering to the tip
    M.line_stroke(f, g, 853.0, 864.2, 1.8, 0.8, AA, 0.5, 0.15, dy=0.55)
    M.line_stroke(f, g, 853.0, 863.8, 1.1, 0.5, CORE, 0.95, 0.2, dy=0.0)
    M.dim_highlight(f, info, LOWER, 0.55)
    M.curve_stroke(f, [(867.0, 450.0), (868.3, 452.5), (868.0, 455.0)], 1.0, CREASE, 0.58)


def post_M2(f, g, info):
    # pressed: the lighter centre gap becomes one continuous seam
    M.line_stroke(f, g, 830.0, 850.0, 1.0, 1.0, SEAM, 0.85, 0.85, fade_in=4.0)
    M.line_stroke(f, g, 855.0, 863.8, 1.2, 0.7, CORE, 0.95, 0.55)
    M.dim_highlight(f, info, LOWER, 0.0, rows=(1.5, 6.0))
    M.dim_highlight(f, info, LOWER, 0.6, rows=(0.4, 1.5))
    M.curve_stroke(f, [(866.0, 453.5), (866.5, 455.0)], 1.0, CREASE, 0.6, taper=0)


def post_M3(f, g, info):
    M.line_stroke(f, g, 849.0, 863.8, 1.15, 0.6, CORE, 0.9, 0.4)
    M.dim_highlight(f, info, LOWER, 0.6, rows=(0.5, 4.0))
    M.dim_highlight(f, info, LOWER, 0.45, rows=(1.2, 4.0), xr=(856, 866))
    # one canine sliver under the raised part of the line
    roi = M.ROI
    top = lambda X: np.maximum(g.line(np.clip(X, 820, 864)) + 0.55, 455.5)
    A1 = M.band_alpha(top, lambda X: np.full_like(X, 456.5), 852, 855, roi, xfade=0.8)
    A2 = M.band_alpha(lambda X: np.full_like(X, 456.5), lambda X: np.full_like(X, 457.5), 852, 855, roi, xfade=0.8)
    A3 = M.band_alpha(lambda X: np.full_like(X, 457.5), lambda X: np.full_like(X, 458.4), 851.6, 855.4, roi, xfade=1.0)
    M.blend(f, roi, A3 * 0.8, AA, 'over')
    M.blend(f, roi, A1 * 0.95, M.hexc('#D9C6C9'), 'over')
    M.blend(f, roi, A2 * 0.95, M.hexc('#ECE0E4'), 'over')
    M.curve_stroke(f, [(866.0, 453.0), (866.6, 454.5), (867.0, 456.0)], 1.0, CREASE, 0.5)


def post_M4(f, g, info):
    roi = M.ROI
    gap = OPT['M4']['gap']
    Lt = lambda X: g.line(np.clip(X, 819.5, 865))
    # interior (dark) fills the whole opening, then the teeth band on top of it
    A_in = M.band_alpha(lambda X: Lt(X) + 0.5, lambda X: Lt(X) + gap(X) + 0.5, 826, 858, roi, xfade=2.0)
    X = np.arange(roi[0], roi[2]).astype(float)
    open_w = np.clip((gap(X) - 1.4) / 1.4, 0, 1)          # interior shows only where the lips are really apart
    M.blend(f, roi, A_in * (0.75 * open_w)[None, :], M.hexc('#4A1214'), 'over')
    tt = lambda X: Lt(X) + 0.5
    tb = lambda X: Lt(X) + 0.5 + np.minimum(1.7, np.maximum(gap(X) - 1.2, 0))
    A_t = M.band_alpha(tt, tb, 834, 850, roi, xfade=2.0)
    M.blend(f, roi, A_t * 0.97, M.hexc('#EEE3E6'), 'over')
    A_ts = M.band_alpha(tt, lambda X: tt(X) + 0.8, 834, 850, roi, xfade=2.0)
    M.blend(f, roi, A_ts * 0.85, M.hexc('#CDB7BA'), 'over')
    # the upper lip line (core) along the top of the opening and on into the curl
    M.line_stroke(f, g, 831.0, 864.6, 1.05, 0.6, CORE, 0.9, 0.4, fade_in=3.0)
    M.dim_highlight(f, info, LOWER, 0.5, rows=(0.4, 3.0))
    M.curve_stroke(f, [(867.0, 451.5), (868.0, 454.5)], 1.0, CREASE, 0.5, taper=0)


POST = {'M1': post_M1, 'M2': post_M2, 'M3': post_M3, 'M4': post_M4}
