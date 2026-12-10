"""Additive, opt-in patch to fix16/defs/tools/defline.py (front defs job, fix round 2).
Adds per-arc-length "opacities" and "colors" lists to line items. Items without them render
exactly as before. Writes atomically (temp file + os.replace)."""
import os, sys
p = sys.argv[1]
src = open(p).read()
assert '"opacities"' not in src, 'already patched'

doc_old = '''     "opacity": 1.0,
     "blend": "ink"'''
doc_new = '''     "opacity": 1.0,
     "opacities": [o0, ..., on]  optional, equal arc-length steps (PCHIP), multiplies
              "opacity" along the line (per pixel, by the nearest centreline point):
              fade a line's weight in or out at a constant width (added fix round 2,
              front defs job),
     "colors": [[r, g, b], ...]  optional, equal arc-length steps (linear), replaces
              "color" along the line: a colour cross-fade within one stroke, e.g. a
              brown tip grading into dark ink (added fix round 2, front defs job),
     "blend": "ink"'''
assert src.count(doc_old) == 1
src = src.replace(doc_old, doc_new)

helper_anchor = '''def load_cov_map(path, shape):'''
helper = '''def _arc_param(C, s, x0, y0, x1, y1):
    """Arc-length fraction (0..1) of the nearest dense centreline point for every pixel centre
    of the box x0..x1, y0..y1 (inclusive). Used by the optional per-line "opacities"/"colors"."""
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    _, j = cKDTree(C).query(np.c_[xx.ravel(), yy.ravel()].astype(np.float64))
    tot = float(s[-1]) if len(s) and s[-1] > 0 else 1.0
    return (np.asarray(s)[j] / tot).reshape(xx.shape)


def _along(vals, u):
    """Values at equal arc-length steps -> per-pixel values at fractions u (PCHIP)."""
    v = np.asarray(vals, float)
    if v.size == 1:
        return np.full(u.shape, float(v[0]))
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(np.linspace(0, 1, v.size), v)(np.clip(u, 0, 1))


def _along_rgb(cols, u):
    """Colours at equal arc-length steps -> per-pixel RGB (h, w, 3), linear per channel."""
    c = np.asarray(cols, float).reshape(-1, 3)
    if len(c) == 1:
        return np.broadcast_to(c[0], u.shape + (3,)).astype(np.float64)
    x = np.linspace(0, 1, len(c))
    uu = np.clip(u, 0, 1)
    return np.stack([np.interp(uu, x, c[:, k]) for k in range(3)], -1)


'''
assert src.count(helper_anchor) == 1
src = src.replace(helper_anchor, helper + helper_anchor)

a_old = '''        a_raw = cov[sl].astype(np.float64) * opacity
'''
a_new = '''        a_raw = cov[sl].astype(np.float64) * opacity
        if typ == 'line' and ('opacities' in it or 'colors' in it):
            # optional per-arc-length opacity / colour (fix round 2 addition; absent = unchanged)
            u_px = _arc_param(C, s, x0, y0, x1, y1)
            if 'opacities' in it:
                a_raw *= np.clip(_along(it['opacities'], u_px), 0.0, 1.0)
            if 'colors' in it:
                col = _along_rgb(it['colors'], u_px)
'''
assert src.count(a_old) == 1
src = src.replace(a_old, a_new)

g_old = '''            Cc = np.minimum(Ob, col[None, None, :]) if it.get('guard', True) else np.broadcast_to(col, Ob.shape)'''
g_new = '''            colb = col if np.ndim(col) == 3 else col[None, None, :]
            Cc = np.minimum(Ob, colb) if it.get('guard', True) else np.broadcast_to(colb, Ob.shape)'''
assert src.count(g_old) == 1
src = src.replace(g_old, g_new)

tmp = p + '.tmp_r2'
open(tmp, 'w').write(src)
os.replace(tmp, p)
print('patched', p)
