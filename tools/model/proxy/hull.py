"""Silhouette carving (visual hull) + a simple shape prior ("proxy") per image row.

Because all four cameras are orthographic and share rows (assumption), the pure visual hull is, row by row,
the product set   {X in F(y) & B'(y)} x {Z in L'(y) & R'(y)}.
The proxy replaces each (X-interval x Z-interval) box with an inscribed superellipse; arm/hand intervals
(not containing the body midline, above the crotch) get a round cross-section of their own width instead of the
full torso depth (the side views cannot separate the arm from the torso).
"""
from common import *

M = masks()
REG = json.load(open(WORK + 'registration.json'))
XMIN, XMAX, ZMIN, ZMAX = -700, 700, -400, 400
Y0, Y1 = 60, 2460
CROTCH_Y = 1300  # front guide row (TURNAROUND): legs separate below this
# Chest rows: in the front A-pose silhouette the upper arms touch the torso from the armpit to ~y 790, so the
# central interval is torso + both arms. Split it with the torso width measured on the canon front
# (HIM_DETAILS: chest 322 px at the mounds; the silhouette gives 280 px at y 800). Prior, documented in REPORT.md.
CHEST_ROWS = (600, 800)
_TY = np.array([600, 680, 744, 800]); _TA = np.array([150, 158, 161, 140]); TORSO_XC = 7.0


def torso_half(y):
    return float(np.interp(y, _TY, _TA))


def view_set_X(k, y):
    m = M[k][y]
    out = np.zeros(XMAX - XMIN + 1, bool)
    Xs = np.arange(XMIN, XMAX + 1)
    if k.startswith('front'):
        u = np.round(REG['cxF'] + Xs).astype(int)
    else:  # back
        u = np.round(REG['cxB'] - Xs).astype(int)
    ok = (u >= 0) & (u < W)
    out[ok] = m[u[ok]]
    return out


def view_set_Z(k, y):
    m = M[k][y]
    out = np.zeros(ZMAX - ZMIN + 1, bool)
    Zs = np.arange(ZMIN, ZMAX + 1)
    if k.startswith('hisleft'):
        u = np.round(REG['czL'] - Zs).astype(int)
    else:
        u = np.round(REG['czR'] + Zs).astype(int)
    ok = (u >= 0) & (u < W)
    out[ok] = m[u[ok]]
    return out


HEAD_POLICY = 'strict'   # 'authority': head rows (y < 560) take width from the front only and depth from his-left only


def row_sets(y, xviews=('front', 'back'), zviews=('hisleft', 'hisright')):
    if HEAD_POLICY == 'authority' and y < 560 and xviews == ('front', 'back') and zviews == ('hisleft', 'hisright'):
        xviews, zviews = ('front',), ('hisleft',)
    xs = np.ones(XMAX - XMIN + 1, bool)
    for k in xviews: xs &= view_set_X(k, y)
    zs = np.ones(ZMAX - ZMIN + 1, bool)
    for k in zviews: zs &= view_set_Z(k, y)
    return xs, zs


def row_solids(y, xviews=('front', 'back'), zviews=('hisleft', 'hisright'), p_body=2.0):
    """List of solids for row y: dict(xc, a, zc, b, p, kind)."""
    xs, zs = row_sets(y, xviews, zviews)
    XI = [(s + XMIN, e + XMIN) for s, e in intervals(xs) if e - s >= 2]
    ZI = [(s + ZMIN, e + ZMIN) for s, e in intervals(zs) if e - s >= 2]
    if not XI or not ZI:
        return [], XI, ZI
    Jw = max(ZI, key=lambda t: t[1] - t[0])
    sol = []
    if CHEST_ROWS[0] <= y <= CHEST_ROWS[1]:
        a_t = torso_half(y); t0, t1 = TORSO_XC - a_t, TORSO_XC + a_t
        XI2 = []
        for (x0, x1) in XI:
            if x0 <= 0 <= x1 and (x1 - x0) > 2 * a_t + 40:
                if x0 < t0 - 10: XI2.append((x0, int(t0) - 1))
                XI2.append((max(x0, int(t0)), min(x1, int(t1))))
                if x1 > t1 + 10: XI2.append((int(t1) + 1, x1))
            else:
                XI2.append((x0, x1))
        XI = XI2
    for (x0, x1) in XI:
        central = x0 <= 0 <= x1
        wide = (x1 - x0) > 120
        if central or (y > CROTCH_Y and wide):
            for (z0, z1) in ZI:
                # torso/head/legs: every Z interval that overlaps the main one's centre band
                if z1 - z0 < 0.25 * (Jw[1] - Jw[0]) and (z0, z1) != Jw:
                    continue
                sol.append(dict(xc=(x0 + x1) / 2, a=(x1 - x0) / 2 + 0.5, zc=(z0 + z1) / 2, b=(z1 - z0) / 2 + 0.5,
                                p=p_body, kind='central' if central else 'leg', X=(x0, x1), Z=(z0, z1)))
        else:
            r = (x1 - x0) / 2 + 0.5
            zc = (Jw[0] + Jw[1]) / 2
            r_z = min(r, (Jw[1] - Jw[0]) / 2 + 0.5)
            sol.append(dict(xc=(x0 + x1) / 2, a=r, zc=zc, b=r_z, p=2.0, kind='limb', X=(x0, x1), Z=(zc - r_z, zc + r_z)))
    return sol, XI, ZI


def inside(sol, X, Z):
    for s in sol:
        if abs((X - s['xc']) / s['a']) ** s['p'] + abs((Z - s['zc']) / s['b']) ** s['p'] <= 1.0:
            return True
    return False


def front_surface_Z(sol, X):
    """max Z of the proxy at (row, X); None if the ray misses."""
    best = None
    for s in sol:
        t = abs((X - s['xc']) / s['a'])
        if t > 1: continue
        z = s['zc'] + s['b'] * (1 - t ** s['p']) ** (1 / s['p'])
        best = z if best is None else max(best, z)
    return best


def back_surface_Z(sol, X):
    best = None
    for s in sol:
        t = abs((X - s['xc']) / s['a'])
        if t > 1: continue
        z = s['zc'] - s['b'] * (1 - t ** s['p']) ** (1 / s['p'])
        best = z if best is None else min(best, z)
    return best


def side_surface_X(sol, Z, sign):
    """max (sign=+1, his-left side) or min (sign=-1) X of the proxy at (row, Z)."""
    best = None
    for s in sol:
        t = abs((Z - s['zc']) / s['b'])
        if t > 1: continue
        x = s['xc'] + sign * s['a'] * (1 - t ** s['p']) ** (1 / s['p'])
        best = x if best is None else (max(best, x) if sign > 0 else min(best, x))
    return best


def voxelize(step=4, xviews=('front', 'back'), zviews=('hisleft', 'hisright'), prior=True):
    ys = np.arange(Y0, Y1, step)
    xg = np.arange(XMIN, XMAX + 1, step)
    zg = np.arange(ZMIN, ZMAX + 1, step)
    V = np.zeros((len(ys), len(xg), len(zg)), bool)
    XX, ZZ = np.meshgrid(xg, zg, indexing='ij')
    for i, y in enumerate(ys):
        if prior:
            sol, _, _ = row_solids(int(y), xviews, zviews)
            occ = np.zeros(XX.shape, bool)
            for s in sol:
                occ |= (np.abs((XX - s['xc']) / s['a']) ** s['p'] + np.abs((ZZ - s['zc']) / s['b']) ** s['p']) <= 1.0
            V[i] = occ
        else:
            xs, zs = row_sets(int(y), xviews, zviews)
            V[i] = np.outer(xs[::step][:len(xg)], zs[::step][:len(zg)])
    return V, ys, xg, zg


if __name__ == '__main__':
    import time
    t = time.time()
    meta = dict(step=4, Y0=Y0, Y1=Y1, XMIN=XMIN, XMAX=XMAX, ZMIN=ZMIN, ZMAX=ZMAX, registration=REG,
                axes='V[iy, ix, iz]; y = Y0 + 4*iy (image row), X = XMIN + 4*ix (his left +), Z = ZMIN + 4*iz (his front +)')
    Vp, ys, xg, zg = voxelize(4, prior=False)
    np.savez_compressed(OUT + 'hull_pure_4px.npz', V=np.packbits(Vp, axis=2), shape=np.array(Vp.shape), meta=json.dumps(meta))
    print('pure hull voxels', int(Vp.sum()), 'in', round(time.time() - t, 1), 's')
    Vq, ys, xg, zg = voxelize(4, prior=True)
    np.savez_compressed(OUT + 'proxy_4px.npz', V=np.packbits(Vq, axis=2), shape=np.array(Vq.shape), meta=json.dumps(meta))
    print('proxy voxels', int(Vq.sum()), 'ratio proxy/pure', round(Vq.sum() / Vp.sum(), 3), 'in', round(time.time() - t, 1), 's')
