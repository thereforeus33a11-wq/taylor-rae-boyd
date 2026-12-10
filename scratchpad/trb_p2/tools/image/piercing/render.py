# render.py: tiny SDF renderer for jewellery at 8x, cel shading per PIERCING_STYLE.md.
# Coordinates: canon 1x continuous px (x right, y down), z toward the viewer. Pixel i covers [i, i+1).
import numpy as np
from scipy import ndimage as ndi

S = 8                                   # supersampling
L3 = np.array([-0.40, -0.62, 0.68]); L3 /= np.linalg.norm(L3)   # key light: up-left-front (spec: glint at ~11 o'clock)
LP = L3[:2] / np.linalg.norm(L3[:2])                            # its direction in the picture plane

def H2(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)

def grid(box):
    x0, y0, x1, y1 = box
    xs = x0 + (np.arange((x1 - x0) * S) + 0.5) / S
    ys = y0 + (np.arange((y1 - y0) * S) + 0.5) / S
    return np.meshgrid(xs, ys)

def down(a):
    """box-downsample an 8x array (H,W[,C]) to 1x"""
    h, w = a.shape[0] // S, a.shape[1] // S
    return a[:h * S, :w * S].reshape(h, S, w, S, *a.shape[2:]).mean((1, 3))

# ---------- rotations / primitives (each returns signed distance for points P (...,3)) ----------
def rot(rx=0, ry=0, rz=0):
    """rotation matrix: first about x (tilt), then y, then z (roll in the picture plane); degrees"""
    a, b, c = np.radians([rx, ry, rz])
    Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

class Sphere:
    def __init__(s, c, r, tag=0): s.c = np.array(c, float); s.r = r; s.tag = tag
    def sd(s, P): return np.linalg.norm(P - s.c, axis=-1) - s.r

class Capsule:                          # straight bar with round ends
    def __init__(s, a, b, r, tag=0): s.a = np.array(a, float); s.b = np.array(b, float); s.r = r; s.tag = tag
    def sd(s, P):
        ba = s.b - s.a; pa = P - s.a
        h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
        return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - s.r

class Torus:
    """ring of major radius R (centre line) and tube radius r, ring in the local xy plane, centre c.
    R_ = rotation local->world. arc=(a0,a1) degrees keeps only that part of the ring (round caps)."""
    def __init__(s, c, R, r, R_=np.eye(3), arc=None, tag=0, rr=None):
        s.c = np.array(c, float); s.R = R; s.r = r; s.M = R_; s.arc = arc; s.tag = tag
    def local(s, P): return (P - s.c) @ s.M          # world -> local (M orthonormal)
    def sd(s, P):
        q = s.local(P)
        rho = np.hypot(q[..., 0], q[..., 1])
        d = np.hypot(rho - s.R, q[..., 2]) - s.r
        if s.arc is None: return d
        a0, a1 = np.radians(s.arc)
        ang = np.arctan2(q[..., 1], q[..., 0])
        # inside the arc?
        mid = (a0 + a1) / 2; half = (a1 - a0) / 2
        dang = np.angle(np.exp(1j * (ang - mid)))
        ins = np.abs(dang) <= half
        e0 = np.array([s.R * np.cos(a0), s.R * np.sin(a0), 0]); e1 = np.array([s.R * np.cos(a1), s.R * np.sin(a1), 0])
        dc = np.minimum(np.linalg.norm(q - e0, axis=-1), np.linalg.norm(q - e1, axis=-1)) - s.r
        return np.where(ins, d, dc)
    def major_angle(s, P):
        q = s.local(P); return np.degrees(np.arctan2(q[..., 1], q[..., 0]))
    def radial_dot(s, P, N):
        """dot of normal with the outward radial (from the ring axis) direction, in world space; <0 = inner surface"""
        q = s.local(P); rad = np.stack([q[..., 0], q[..., 1], 0 * q[..., 0]], -1)
        rad /= np.linalg.norm(rad, axis=-1, keepdims=True) + 1e-9
        return np.einsum('...k,...k', rad @ s.M.T, N)

def scene_sd(prims, P):
    ds = np.stack([p.sd(P) for p in prims], 0)
    return ds.min(0), ds.argmin(0)

def raymarch(prims, X, Y, zmax=40.0, iters=160, eps=1e-3):
    """orthographic rays from z=+zmax toward -z. Returns hit mask, P (hit points), N (normals), prim index"""
    P = np.stack([X, Y, np.full_like(X, zmax)], -1)
    t = np.zeros_like(X); alive = np.ones(X.shape, bool); hit = np.zeros(X.shape, bool)
    for _ in range(iters):
        d, _ = scene_sd(prims, P)
        hit |= alive & (d < eps)
        alive &= ~hit & (t < 2 * zmax)
        if not alive.any(): break
        step = np.where(alive, np.maximum(d, eps * 0.5), 0)
        t += step; P[..., 2] -= step
    h = 1e-3
    def f(dx, dy, dz): return scene_sd(prims, P + np.array([dx, dy, dz]))[0]
    N = np.stack([f(h, 0, 0) - f(-h, 0, 0), f(0, h, 0) - f(0, -h, 0), f(0, 0, h) - f(0, 0, -h)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    _, idx = scene_sd(prims, P)
    return hit, P, N, idx

def contour_lines(vis, Z, width_px, depth_jump, ids=None):
    """outline mask at 8x: silhouette (within width of not-visible) + depth discontinuities (far side of a near edge).
    With ids, depth lines are drawn only where a DIFFERENT primitive is in front (no false lines on steep sphere rims)."""
    w = width_px * S
    dist_out = ndi.distance_transform_edt(vis)
    line = vis & (dist_out <= w)
    k = int(np.ceil(w)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; fp = (xx ** 2 + yy ** 2) <= w * w
    if ids is None:
        Zf = np.where(vis, Z, -1e9)
        zmax = ndi.maximum_filter(Zf, footprint=fp)
        line |= vis & ((zmax - Z) > depth_jump)
    else:
        for k_ in np.unique(ids[vis]):
            zk = ndi.maximum_filter(np.where(vis & (ids == k_), Z, -1e9), footprint=fp)
            line |= vis & (ids != k_) & (zk > Z + 0.05)
    return line

def smooth_step(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

# ---------- shading ----------
def shade_black(N, P, c, r, pal, rim_side=(30, 130)):
    """glossy black sphere-like: 3 tones by lambert, crisp specular, warm reflected crescent. P,c for crescent geometry."""
    lam = N @ L3
    lit, core, dark = pal['lit'], pal['core'], pal['dark']
    tl = pal.get('th_lit', (0.60, 0.80)); td = pal.get('th_dk', (0.10, 0.32))
    a_lit = smooth_step(tl[0], tl[1], lam)          # lit upper-left
    a_dk = 1 - smooth_step(td[0], td[1], lam)       # deep lower-right
    col = core[None, None] * np.ones(lam.shape + (3,))
    col = col * (1 - a_lit[..., None]) + lit * a_lit[..., None]
    col = col * (1 - a_dk[..., None]) + dark * a_dk[..., None]
    # reflected light: thin crescent just inside the outline at 4-7 o'clock (skin bounce)
    dx = P[..., 0] - c[0]; dy = P[..., 1] - c[1]; rr = np.hypot(dx, dy) / r
    ang = np.degrees(np.arctan2(dy, dx))            # 0 right, 90 down
    a0, a1 = rim_side; amid = (a0 + a1) / 2; ah = (a1 - a0) / 2
    wang = 1 - smooth_step(0.55, 1.0, np.abs(ang - amid) / ah)
    wrad = smooth_step(pal.get('rin', 0.50), pal.get('rin', 0.50) + 0.12, rr) * (1 - smooth_step(pal.get('rout', 0.74) - 0.06, pal.get('rout', 0.74), rr))
    a_rf = (wang * wrad * pal.get('rk', 0.9))[..., None]
    col = col * (1 - a_rf) + pal['refl'] * a_rf
    # specular (Blinn, view along z)
    H = L3 + np.array([0, 0, 1.0]); H /= np.linalg.norm(H)
    nh = N @ H
    th = pal.get('spec_th', 0.955)
    a_edge = smooth_step(th - 0.012, th, nh)[..., None]
    a_core = smooth_step(th + 0.008, th + 0.02, nh)[..., None]
    col = col * (1 - a_edge) + pal['spec_edge'] * a_edge
    col = col * (1 - a_core) + pal['spec'] * a_core
    return col

def shade_chrome(N, pal, gain=None, inner=None):
    """cel chrome tube: bands by u = n_xy . LP (lit edge +1 .. shadow edge -1):
    lit body | highlight stripe | dark core | shadow body | reflected (warm)."""
    u = N[..., 0] * LP[0] + N[..., 1] * LP[1]
    g = np.ones(u.shape) if gain is None else gain
    b = pal['bands']                                  # thresholds (lit>, stripe>, core>, body>)
    col = np.empty(u.shape + (3,))
    col[:] = pal['refl']
    sm = 0.05
    def lay(c, a):
        nonlocal col; col = col * (1 - a[..., None]) + c * a[..., None]
    lay(pal['shadow'], smooth_step(b[3] - sm, b[3] + sm, u))
    lay(pal['core'], smooth_step(b[2] - sm, b[2] + sm, u))
    stripe_lo = b[1] + (1 - g) * 0.6
    lay(pal['stripe'], smooth_step(stripe_lo - sm, stripe_lo + sm, u) * (g > 0.02))
    lay(pal['lit'], smooth_step(b[0] - sm, b[0] + sm, u))
    if inner is not None:                             # inner surface of a ring (faces the lobe): darker
        lay(pal['core'], np.clip(inner, 0, 1) * 0.55)
    return col

# ---------- tube shading by cross-section angle (clean bands along any tube) ----------
HV = L3 + np.array([0, 0, 1.0]); HV /= np.linalg.norm(HV)

def torus_tangent(tor, P):
    q = tor.local(P); t = np.stack([-q[..., 1], q[..., 0], 0 * q[..., 0]], -1)
    t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-9
    return t @ tor.M.T

def capsule_tangent(cap, P):
    d = cap.b - cap.a; d = d / np.linalg.norm(d); return np.broadcast_to(d, P.shape)

def tube_alpha(N, T):
    """signed angle (deg) of the normal around the tube axis, 0 = highlight direction, + toward the lit silhouette"""
    e1 = HV - (T @ HV)[..., None] * T
    e1 /= np.linalg.norm(e1, axis=-1, keepdims=True) + 1e-9
    e2 = np.cross(T, e1)
    s = np.sign(e2 @ L3); s[s == 0] = 1
    e2 *= s[..., None]
    return np.degrees(np.arctan2(np.einsum('...k,...k', N, e2), np.einsum('...k,...k', N, e1)))

def shade_tube(N, T, pal, gain=None, inner=None):
    """bands by cross-section angle a: lit body (a>a_lit) | stripe | dark core | shadow body | reflected"""
    a = tube_alpha(N, T)
    g = np.ones(a.shape) if gain is None else gain
    b = pal['abands']        # (lit_from, stripe_from, core_from, shadow_from)
    sm = 3.0
    col = np.empty(a.shape + (3,)); col[:] = pal['refl']
    def lay(c, w):
        nonlocal col; col = col * (1 - w[..., None]) + np.asarray(c) * w[..., None]
    lay(pal['shadow'], smooth_step(b[3] - sm, b[3] + sm, a))
    lay(pal['core'], smooth_step(b[2] - sm, b[2] + sm, a))
    lo = b[1] + (1 - g) * (b[0] - b[1] + 2)              # gain shrinks the stripe from its shadow side
    lay(pal['stripe'], smooth_step(lo - sm, lo + sm, a) * (g > 0.02))
    lay(pal['lit'], smooth_step(b[0] - sm, b[0] + sm, a))
    if inner is not None: lay(pal['core'], np.clip(inner, 0, 1) * 0.5)
    return col, a

def zflip(M):
    """same silhouette, near and far swapped"""
    F = np.diag([1.0, 1.0, -1.0]); return F @ M @ F
