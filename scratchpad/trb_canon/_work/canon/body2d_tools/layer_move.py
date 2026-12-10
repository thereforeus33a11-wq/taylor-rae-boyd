"""layer_move.py: give pixels the split put in the wrong layer to the layer they belong to.

move_down(L, upper, lower, mask): the `upper` layer's pixels inside `mask` (full-frame bool) are composited over the
`lower` layer's pixels there (premultiplied "over") and removed from `upper`. The dressed composite is unchanged
wherever no built layer between the two z values covers the pixel; those pixels are left where they are.
Returns (upper_rgba, lower_rgba, report) as full-frame uint8 arrays (copies).

move_up(L, lower, upper, mask): the same the other way: the `lower` layer's pixels inside `mask` go into the `upper`
layer (the upper pixel composited over them) and are removed from `lower`."""
import numpy as np
import ulib


def move_down(L, upper, lower, mask, layers=None):
    layers = layers or {}
    get = lambda n: layers[n] if n in layers else L.rgba(n)
    zu, zl = L.z(upper), L.z(lower)
    assert zl < zu
    U = get(upper).copy()
    D = get(lower).copy()
    m = mask & (U[..., 3] > 0)
    blocked = np.zeros_like(m)
    for n in L.built():
        if zl < L.z(n) < zu:
            blocked |= get(n)[..., 3] > 0
    m &= ~blocked
    ys, xs = np.nonzero(m)
    u = U[ys, xs].astype(np.float64)
    d = D[ys, xs].astype(np.float64)
    au, ad = u[:, 3:] / 255.0, d[:, 3:] / 255.0
    ao = au + ad * (1 - au)
    co = (u[:, :3] * au + d[:, :3] * ad * (1 - au)) / np.maximum(ao, 1e-9)
    # premultiplied "over", stored back as straight alpha in 8 bits
    D[ys, xs, :3] = np.clip(np.round(co), 0, 255).astype(np.uint8)
    D[ys, xs, 3] = np.clip(np.round(ao[:, 0] * 255), 0, 255).astype(np.uint8)
    U[ys, xs] = 0
    return U, D, dict(moved_px=int(m.sum()), blocked_px=int((mask & blocked).sum()))


def move_up(L, lower, upper, mask, layers=None):
    layers = layers or {}
    get = lambda n: layers[n] if n in layers else L.rgba(n)
    zl, zu = L.z(lower), L.z(upper)
    assert zl < zu
    D = get(lower).copy()
    U = get(upper).copy()
    m = mask & (D[..., 3] > 0)
    blocked = np.zeros_like(m)
    for n in L.built():
        if zl < L.z(n) < zu:
            blocked |= get(n)[..., 3] > 0
    m &= ~blocked
    ys, xs = np.nonzero(m)
    u = U[ys, xs].astype(np.float64)
    d = D[ys, xs].astype(np.float64)
    au, ad = u[:, 3:] / 255.0, d[:, 3:] / 255.0
    ao = au + ad * (1 - au)
    co = (u[:, :3] * au + d[:, :3] * ad * (1 - au)) / np.maximum(ao, 1e-9)
    U[ys, xs, :3] = np.clip(np.round(co), 0, 255).astype(np.uint8)
    U[ys, xs, 3] = np.clip(np.round(ao[:, 0] * 255), 0, 255).astype(np.uint8)
    D[ys, xs] = 0
    return D, U, dict(moved_px=int(m.sum()), blocked_px=int((mask & blocked).sum()))


def dressed_check(L, overrides, box=None):
    """Composite of every built layer (with `overrides` {name: rgba}) against body.jpg: float and 8-bit GPU order."""
    names = [n for n in L.built() if n not in overrides]
    extra = {n: (L.z(n), a) for n, a in overrides.items()}
    x0, y0, x1, y1 = box or (0, 0, L.W, L.H)
    src = L.src[y0:y1, x0:x1]
    c, _ = ulib.composite(L, names, extra=extra, box=box)
    g = ulib.gpu_composite(L, names, extra=extra, box=box)
    return dict(float=ulib.diffstat(c, src), gpu=ulib.diffstat(g, src))
