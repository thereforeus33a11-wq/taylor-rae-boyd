"""Almond, lidded adult eyes (front and profile), pixel work only.
Wraps facecues.eye_edit (iris scale over a rebuilt eye-white plate, upper lid lowered, inner corner in) and adds:
  - outer third of the lower lash line raised (a smooth field, fading to 0 at the iris), so the corner tapers;
  - eye-white shine down: specular pixels pulled toward the eye-white median, then the white a few % darker;
  - the visible wing tip (his left, front) extended along its own direction.
No catchlight is added. Liner thickness, lashes and the purple shadow are not repainted."""
import copy, numpy as np, cv2
from scipy import ndimage as ndi
import base  # noqa: F401
import canon as C, facecues as FC

FRONT = copy.deepcopy(FC.EYES['front'])
FRONT[0]['corner'] = (803.0, 378.0, -1)          # his right: inner corner (towards the nose) moves left, i.e. in
PROFILE = copy.deepcopy(FC.EYES['hisleft'])
# outer third of the lower lash line: (control points of the lash-line centre), x full..fade range
LOWER = {
 'his right': dict(pts=[(734, 393), (742, 396), (750, 397), (758, 397), (766, 397)], full=(736, 749), zero=(730, 760)),
 'his left': dict(pts=[(912, 387), (918, 386), (926, 382), (934, 377), (942, 372)], full=(927, 938), zero=(918, 944)),
}
WING = {'his left': dict(tip=(961.0, 341.5), back=(945.0, 352.5))}


def lower_lid_raise(img, name, amp):
    cfg = LOWER[name]
    P = np.array(cfg['pts'], np.float64)
    (f0, f1), (z0, z1) = cfg['full'], cfg['zero']

    def inv(x, y):
        yc = np.interp(x, P[:, 0], P[:, 1])
        wx = np.where(x < f0, FC.smoothstep((x - z0) / (f0 - z0)), np.where(x > f1, FC.smoothstep((z1 - x) / (z1 - f1)), 1.0))
        t = y - yc
        vy = np.where(t < 0, np.clip(1 + t / 8.0, 0, 1), np.clip(1 - t / 7.0, 0, 1))
        vy = FC.smoothstep(vy)
        return x, y + amp * wx * vy               # content moves up by amp*w
    x0 = int(min(z0, P[:, 0].min())) - 2; x1 = int(max(z1, P[:, 0].max())) + 3
    y0 = int(P[:, 1].min()) - 10; y1 = int(P[:, 1].max()) + 10
    F = FC.Field((x0, y0, x1, y1)); F.add_last(inv)
    return np.clip(np.rint(F.apply(img)), 0, 255).astype(np.uint8)


def eye_mask(a, box):
    """Eye opening (white + iris) inside box, as in femme_measure.eye_stats."""
    f = a.astype(int); L = C.lum(a)
    x0, y0, x1, y1 = box; sub = f[y0:y1, x0:x1]; Ls = L[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    sclera = (Ls > 150) & (np.abs(R - B) < 30) & (R - G < 35)
    iris = (B > G + 8) & (R > G) & (Ls < 170) & (Ls > 25)
    lab, n = ndi.label(ndi.binary_closing(sclera | iris, iterations=1))
    sz = ndi.sum(np.ones_like(Ls), lab, range(1, n + 1))
    eye = ndi.binary_fill_holes(lab == np.argmax(sz) + 1)
    m = np.zeros(L.shape, bool); m[y0:y1, x0:x1] = eye
    s = np.zeros(L.shape, bool); s[y0:y1, x0:x1] = sclera & eye & ~iris
    return m, s


def shine_down(img, box, spec_pull=0.5, darken=0.04, thr=232):
    _, scl = eye_mask(img, box)
    f = img.astype(np.float32); L = f.mean(-1)
    med = np.median(f[scl & (L <= thr)], 0)
    spec = scl & (L > thr)
    w = np.zeros(L.shape, np.float32); w[spec] = spec_pull
    f = f * (1 - w[..., None]) + med * w[..., None]
    d = np.zeros(L.shape, np.float32); d[scl] = darken
    f = f * (1 - d[..., None])
    return np.clip(np.rint(f), 0, 255).astype(np.uint8), dict(specular_px=int(spec.sum()), sclera_px=int(scl.sum()),
                                                              median=[round(float(v), 1) for v in med])


def wing_extend(img, name, ext, s_back=12.0, s_across=2.2):
    cfg = WING[name]
    T = np.array(cfg['tip']); Bk = np.array(cfg['back'])
    u = (T - Bk) / np.linalg.norm(T - Bk); n = np.array([-u[1], u[0]])

    def inv(x, y):
        rx, ry = x - T[0], y - T[1]
        s = rx * u[0] + ry * u[1]; t = rx * n[0] + ry * n[1]
        a = np.where(s < 0, FC.smoothstep((s + s_back) / s_back),
                     np.where(s <= ext, 1.0, FC.smoothstep(1 - (s - ext) / 3.0)))
        g = np.exp(-t ** 2 / (2 * s_across ** 2))
        d = ext * a * g
        return x - d * u[0], y - d * u[1]
    x0 = int(min(T[0], Bk[0])) - 16; x1 = int(max(T[0], Bk[0])) + 12
    y0 = int(min(T[1], Bk[1])) - 12; y1 = int(max(T[1], Bk[1])) + 12
    F = FC.Field((x0, y0, x1, y1)); F.add_last(inv)
    return np.clip(np.rint(F.apply(img)), 0, 255).astype(np.uint8)


def front(img, k, lid, corner, lower, spec_pull, darken, wing, log):
    a = img
    for cfg in FRONT:
        lg = {'eye': cfg['name']}
        a = FC.eye_edit(a, cfg, k, lid, corner_dx=corner, log=lg)
        if lower:
            a = lower_lid_raise(a, cfg['name'], lower)
        a, sh = shine_down(a, cfg['box'], spec_pull, darken)
        lg['shine'] = sh
        if wing and cfg['name'] in WING:
            a = wing_extend(a, cfg['name'], wing)
            lg['wing_ext_px'] = wing
        lg['lower_lid_raise_px'] = lower
        log.append(lg)
    return a


def profile(img, lid, spec_pull, darken, log):
    cfg = PROFILE[0]
    lg = {'eye': cfg['name']}
    a = FC.eye_edit(img, cfg, 1.0, lid, log=lg)
    a, sh = shine_down(a, cfg['box'], spec_pull, darken)
    lg['shine'] = sh
    log.append(lg)
    return a
