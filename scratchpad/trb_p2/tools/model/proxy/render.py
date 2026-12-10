"""Orthographic renders of the proxy at any yaw, plus silhouette agreement with the drawn views.
Yaw th (deg): 0 = front camera, 90 = his-left camera, 180 = back, 270 = his-right.
Camera direction d = (sin th, 0, cos th); image-right r = (cos th, 0, -sin th); u = U0[th] + p.r ; v = Y.
"""
from hull import *

VIEW_YAW = {'front': 0, 'hisleft': 90, 'back': 180, 'hisright': 270}


def U0(th):
    """Image column of the body-frame origin for a yaw; for the four drawn views it matches their registration."""
    th = th % 360
    if th == 0: return REG['cxF']
    if th == 90: return REG['czL']
    if th == 180: return REG['cxB']
    if th == 270: return REG['czR']
    return W / 2


def project(P, th):
    """P = (X, Y, Z) -> (u, v, depth toward camera)."""
    t = np.radians(th)
    X, Y, Z = P
    u = U0(th) + X * np.cos(t) - Z * np.sin(t)
    dep = X * np.sin(t) + Z * np.cos(t)
    return u, Y, dep


def occupancy_row(y, step=2, xviews=('front', 'back'), zviews=('hisleft', 'hisright'), prior=True):
    xg = np.arange(XMIN, XMAX + 1, step); zg = np.arange(ZMIN, ZMAX + 1, step)
    XX, ZZ = np.meshgrid(xg, zg, indexing='ij')
    if prior:
        sol, _, _ = row_solids(y, xviews, zviews)
        occ = np.zeros(XX.shape, bool)
        for s in sol:
            occ |= (np.abs((XX - s['xc']) / s['a']) ** s['p'] + np.abs((ZZ - s['zc']) / s['b']) ** s['p']) <= 1.0
    else:
        xs, zs = row_sets(y, xviews, zviews)
        occ = np.outer(xs[::step][:len(xg)], zs[::step][:len(zg)])
    return XX[occ], ZZ[occ]


def render(th, step=2, rows=None, xviews=('front', 'back'), zviews=('hisleft', 'hisright'), prior=True):
    """Return depth image (H x W, -inf where empty) at full frame size, rows sampled every `step` then filled."""
    t = np.radians(th)
    D = np.full((H, W), -np.inf, np.float32)
    rows = rows if rows is not None else range(Y0, Y1, step)
    for y in rows:
        X, Z = occupancy_row(y, step, xviews, zviews, prior)
        if X.size == 0: continue
        u = np.round(U0(th) + X * np.cos(t) - Z * np.sin(t)).astype(int)
        dep = (X * np.sin(t) + Z * np.cos(t)).astype(np.float32)
        ok = (u >= 0) & (u < W)
        row = np.full(W, -np.inf, np.float32)
        np.maximum.at(row, u[ok], dep[ok])
        # fill 1-px gaps from the 2-px sampling
        for dy in range(step):
            if y + dy < H: D[y + dy] = row
    # close tiny horizontal gaps
    m = np.isfinite(D)
    Dm = np.where(m, D, -1e9)
    Dc = ndimage.grey_dilation(Dm, size=(1, step + 1))
    fill = (~m) & ndimage.binary_closing(m, structure=np.ones((1, step + 1)))
    D[fill] = Dc[fill]
    return D


def shade(D, light=(-0.4, -0.5, 0.77)):
    m = np.isfinite(D)
    Dz = np.where(m, D, np.nan)
    Df = np.where(m, D, ndimage.grey_dilation(np.where(m, D, -1e9), size=5))
    Df = ndimage.gaussian_filter(np.where(m, Df, 0).astype(np.float32), 1.2)
    gy, gx = np.gradient(Df)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array(light, float); L /= np.linalg.norm(L)
    s = np.clip(n @ L, 0, 1) * 0.75 + 0.25
    rgb = np.zeros(D.shape + (3,), np.uint8) + np.array([235, 235, 238], np.uint8)
    col = (np.array([150, 170, 200])[None, None, :] * s[..., None]).astype(np.uint8)
    rgb[m] = col[m]
    return rgb


if __name__ == '__main__':
    stats = {}
    for k, th in VIEW_YAW.items():
        D = render(th)
        P = np.isfinite(D)
        S = M[k]
        inter = (P & S).sum(); uni = (P | S).sum()
        stats[k] = dict(iou=round(float(inter / uni), 4),
                        view_px_not_covered_by_proxy=int((S & ~P).sum()),
                        frac_view_lost=round(float((S & ~P).sum() / S.sum()), 4),
                        proxy_px_outside_view=int((P & ~S).sum()))
        np.save(WORK + f'depth_{k}.npy', D.astype(np.float16))
        print(k, stats[k])
    save_json(stats, WORK + 'silhouette_agreement.json')
