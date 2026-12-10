# strokes.py: 2D tube strokes with pseudo-3D normals (for hoops whose canon drawing is a C/J stroke).
import numpy as np
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from render import S, grid, shade_tube, smooth_step

def stroke_samples(pts, vals, step=0.04, smooth=0.0):
    pts = np.asarray(pts, float)
    k = min(3, len(pts) - 1)
    tck, u = splprep([pts[:, 0], pts[:, 1]], s=smooth, k=k)
    L = np.sum(np.hypot(*np.diff(pts, axis=0).T))
    uu = np.linspace(0, 1, max(50, int(L / step)))
    x, y = splev(uu, tck); dx, dy = splev(uu, tck, der=1)
    t = np.stack([dx, dy], -1); t /= np.linalg.norm(t, axis=-1, keepdims=True)
    # per-point values: interpolate by control-point parameter
    out = {k_: np.interp(uu, u, np.asarray(v, float)) for k_, v in vals.items()}
    return np.stack([x, y], -1), t, uu, out

def strokes_layer(box, strokes, pal, gain_fn=None):
    """strokes: list of dict(pts, w, z, g [, dark] , cut=(bool,bool)). Returns col8, vis8, depth8, N, T, sid"""
    X, Y = grid(box); P2 = np.stack([X, Y], -1).reshape(-1, 2)
    best = np.full(X.size, -1e9); N = np.zeros((X.size, 3)); T = np.zeros((X.size, 3)); G = np.ones(X.size)
    D = np.zeros(X.size); sid = np.full(X.size, -1); ZB = np.full(X.size, -1e9)
    for si, st in enumerate(strokes):
        n = len(st['pts'])
        vals = dict(w=st['w'] if np.ndim(st['w']) else [st['w']] * n, z=st.get('z', [0] * n), g=st.get('g', [1] * n),
                    dark=st.get('dark', [0] * n))
        C, Tt, uu, v = stroke_samples(st['pts'], vals)
        tree = cKDTree(C); dist, j = tree.query(P2)
        vec = P2 - C[j]; w = v['w'][j]
        along = np.einsum('ij,ij->i', vec, Tt[j])
        inside = dist < w
        cut0, cut1 = st.get('cut', (True, True))
        if cut0: inside &= ~((j == 0) & (along < -1e-3))
        if cut1: inside &= ~((j == len(C) - 1) & (along > 1e-3))
        perp = vec - along[:, None] * Tt[j] if True else vec
        n2 = perp / w[:, None]; n2n = np.linalg.norm(n2, axis=-1)
        n2 = np.where((n2n > 0.999)[:, None], n2 / n2n[:, None] * 0.999, n2)
        nz = np.sqrt(np.clip(1 - np.sum(n2 ** 2, -1), 0, 1))
        depth = v['z'][j] + nz * w
        take = inside & (depth > best)
        best[take] = depth[take]
        N[take] = np.concatenate([n2, nz[:, None]], -1)[take]
        T[take] = np.concatenate([Tt[j], np.zeros((len(j), 1))], -1)[take]
        G[take] = v['g'][j][take]; D[take] = v['dark'][j][take]; sid[take] = si; ZB[take] = v['z'][j][take]
    sh = X.shape
    vis = (best > -1e8).reshape(sh)
    N = N.reshape(sh + (3,)); T = T.reshape(sh + (3,)); G = G.reshape(sh); D = D.reshape(sh)
    g = G if gain_fn is None else G * gain_fn(X, Y)
    col, a = shade_tube(N, T, pal, gain=g)
    col = col * (1 - D[..., None]) + pal['core'] * D[..., None]
    depth = np.where(vis, best.reshape(sh), -1e9)
    strokes_layer.zbase = ZB.reshape(sh)
    return col, vis, depth, N, T, sid.reshape(sh)
