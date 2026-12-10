"""Fix round 2, metal: refit each rebuilt item's clean geometry to the art's own half-level edge.
The F metal step drew items from measured geometry that came out smaller than the art (navel ring band 20-27%
thinner, left-cuff cones 10-14% smaller) and refilled the halo with Telea inpaint (concentric arcs).
Per item, on the 2x:
  - along the normal of every boundary pixel of the item's geometry, find where the bicubic 2x of the final crosses
    the art's half level; the median offset (per edge: outer / inner for a ring) moves that edge;
  - the geometry is re-rendered with that offset (still a clean ellipse / cone / triangle, antialiased);
  - colour in the new rim = the master's own metal from pixels well inside the old item (no dark edge rim);
  - skin round dark-on-skin items is refilled by normalized convolution from outside a thin halo (no arcs, no patch);
  - a gain per item holds the item's mean brightness at 1x to the art's."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
sys.path.insert(0, CL + '/trial_C/code')
import run_C, copy
from c_metal2 import item_alpha

def items(names):
    out = []; seen = set()
    for k in run_C.CFG:
        for it in run_C.CFG[k]['items']:
            if it['name'] in names and it['name'] not in seen: seen.add(it['name']); out.append(copy.deepcopy(it))
    return out

def nconv(img, w, sig):
    num = cv2.GaussianBlur(img * w[..., None], (0, 0), sig); den = cv2.GaussianBlur(w, (0, 0), sig)
    return num / np.maximum(den, 1e-4)[..., None], den

def edge_offsets(ag, Lb, T, sense, classes, rng=(-6, 8), mode='level'):
    """median signed offset (2x px, + = outward) from the geometry edge to the art's T crossing, per edge class"""
    inside = ag > 0.5
    bd = inside & ~ndi.binary_erosion(inside)
    sd = ndi.distance_transform_edt(inside) - ndi.distance_transform_edt(~inside)
    sd = ndi.gaussian_filter(sd, 1.0)
    ny, nx = np.gradient(sd); nn = np.hypot(nx, ny) + 1e-6; nx, ny = -nx / nn, -ny / nn   # outward
    ys, xs = np.nonzero(bd)
    ts = np.arange(rng[0], rng[1] + 0.01, 0.25)
    X = xs[:, None] + ts[None] * nx[ys, xs][:, None]; Y = ys[:, None] + ts[None] * ny[ys, xs][:, None]
    prof = ndi.map_coordinates(Lb, [Y.ravel(), X.ravel()], order=1, mode='nearest').reshape(X.shape)
    inb = sense * (prof - T) > 0          # True = metal side
    dp = np.gradient(prof, axis=1) * (-sense)   # >0 where it steps from metal to surround going outward
    res = {}
    cls = classes(ys, xs, nx[ys, xs], ny[ys, xs])
    for c in np.unique(cls):
        offs = []
        for i in np.nonzero(cls == c)[0]:
            if mode == 'level':
                row = inb[i]
                cr = np.nonzero(row[:-1] & ~row[1:])[0]
                if len(cr) == 0: continue
                t = ts[cr] + 0.125
            else:   # steepest step metal -> surround (the edge's middle, whatever the levels either side)
                g = dp[i]; pk = np.nonzero((g[1:-1] >= g[:-2]) & (g[1:-1] >= g[2:]) & (g[1:-1] > 0.35 * g.max()) & (g[1:-1] > 2))[0] + 1
                if len(pk) == 0: continue
                t = ts[pk]
            offs.append(t[np.argmin(np.abs(t))])
        res[c] = (float(np.median(offs)), len(offs)) if offs else (0.0, 0)
    return res

def offset_item(it, d):
    """re-render parameters with edge offsets d (dict class->2x px); 1x units are d/2"""
    it = copy.deepcopy(it); k = it['kind']
    if k == 'sphere':
        it['rx'] += d[0] / 2; it['ry'] += d[0] / 2
    elif k == 'ring':
        it['rx'] += d[0] / 2; it['ry'] += d[0] / 2
        it['rxi'] -= d.get(1, 0) / 2; it['ryi'] -= d.get(1, 0) / 2
    elif k == 'cone':
        c = np.array(it['c']); tip = np.array(it['tip']); ax = (tip - c) / np.linalg.norm(tip - c)
        it['rx'] += d[0] / 2; it['ry'] += d[0] / 2; it['tip'] = tuple(tip + ax * d[0] / 2)
    elif k == 'tri':
        P = np.array(it['pts'], float); c = P.mean(0); out = []
        for i in range(3):
            a, p, b = P[i - 1], P[i], P[(i + 1) % 3]
            u = (a - p) / np.linalg.norm(a - p); v = (b - p) / np.linalg.norm(b - p)
            ang = np.arccos(np.clip(u @ v, -1, 1)); bis = -(u + v); bis /= np.linalg.norm(bis)
            out.append(tuple(p + bis * (d[0] / 2) / np.sin(ang / 2)))
        it['pts'] = out
    return it

def classes_for(it, ox, oy):
    if it['kind'] == 'ring':
        c = (np.array(it['c']) - [ox, oy]) * 2
        return lambda ys, xs, nx, ny: (((xs - c[0]) * nx + (ys - c[1]) * ny) < 0).astype(int)   # 1 = inner edge
    return lambda ys, xs, nx, ny: np.zeros(len(ys), int)

def polar_r(rx, ry, th):
    return rx * ry / np.sqrt((ry * np.cos(th)) ** 2 + (rx * np.sin(th)) ** 2 + 1e-9)

def remap_colour(m, it_old, it_new, ag, an, ox, oy, inset=1.0, ang_step=3.0):
    """colour for the refit item: the old item's own pixels, stretched so the new edge samples the old item
    'inset' px (2x) inside its old edge. Keeps the item's own shading and highlight, just resized."""
    H, W = ag.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if it_old['kind'] == 'ring':
        c = (np.array(it_old['c']) - [ox, oy]) * 2
        dx, dy = xx - c[0], yy - c[1]; th = np.arctan2(dy, dx); r = np.hypot(dx, dy)
        ro_n = polar_r(it_new['rx'] * 2, it_new['ry'] * 2, th); ri_n = polar_r(it_new['rxi'] * 2, it_new['ryi'] * 2, th)
        ro_o = polar_r(it_old['rx'] * 2, it_old['ry'] * 2, th); ri_o = polar_r(it_old['rxi'] * 2, it_old['ryi'] * 2, th)
        t = (r - ri_n) / np.maximum(ro_n - ri_n, 1e-3)
        r_o = (ri_o + inset) + np.clip(t, 0, 1) * (ro_o - ri_o - 2 * inset)
        # smooth along the ring (Gaussian over angle): no flat patches or mottling, the radial shading kept
        acc = 0; ws = 0
        for k in range(-4, 5):
            w = np.exp(-0.5 * (k / 2.0) ** 2); tk = th + np.deg2rad(ang_step * k)
            rk = (ri_o + inset) + np.clip(t, 0, 1) * (polar_r(it_old['rx'] * 2, it_old['ry'] * 2, tk) - polar_r(it_old['rxi'] * 2, it_old['ryi'] * 2, tk) - 2 * inset)
            rk = rk - ri_o + polar_r(it_old['rxi'] * 2, it_old['ryi'] * 2, tk)
            sx, sy = c[0] + np.cos(tk) * rk, c[1] + np.sin(tk) * rk
            acc = acc + w * cv2.remap(m, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); ws += w
        return acc / ws
    else:
        cy, cx = ndi.center_of_mass(an > 0.5)
        r_o = np.sqrt((ag > 0.5).sum() / np.pi); r_n = np.sqrt((an > 0.5).sum() / np.pi)
        k = max(r_o - inset, 1) / max(r_n, 1)
        sx, sy = cx + (xx - cx) * k, cy + (yy - cy) * k
    return cv2.remap(m, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def fix_group(m2, fin, box, its, T, sense, est='level', fixed=None, lim=(-1, 6), refill=0, refill_sig=4.0, gain=True, protect=None):
    """its: items; est: 'level' or 'grad' (or a dict name->mode); fixed: dict name->{class: offset 2x px}"""
    x0, y0, x1, y1 = box; H, W = 2 * (y1 - y0), 2 * (x1 - x0)
    m = m2[2 * y0:2 * y1, 2 * x0:2 * x1].copy()
    b = cv2.resize(fin[y0 - 4:y1 + 4, x0 - 4:x1 + 4], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)[8:-8, 8:-8]
    Lb = lum(b); Lbs = cv2.GaussianBlur(Lb, (0, 0), 0.7)
    info = []; groups = []; A_all = np.zeros((H, W), np.float32)
    for it in its:
        ag = item_alpha(it, H, W, x0, y0)
        mode = est.get(it['name'], 'level') if isinstance(est, dict) else est
        offs = edge_offsets(ag, Lb if mode == 'level' else Lbs, T, sense, classes_for(it, x0, y0), mode=mode)
        d = {c: float(np.clip(v[0], *lim)) for c, v in offs.items()}
        if fixed and it['name'] in fixed: d = dict(fixed[it['name']])
        it2 = offset_item(it, d)
        an = item_alpha(it2, H, W, x0, y0)
        col = remap_colour(m, it, it2, ag, an, x0, y0)
        groups.append((it2, ag, an, col))
        A_all = np.maximum(A_all, an)
        info.append(dict(name=it['name'], mode=mode, measured_2x={int(c): [round(v[0], 2), v[1]] for c, v in offs.items()},
                         used_2x={int(c): round(v, 2) for c, v in d.items()}))
    if refill:
        halo = ndi.binary_dilation(A_all > 0.02, iterations=refill)
        if protect:   # 1x boxes where the art's own shading round the item is kept (no refill)
            for px0, py0, px1, py1 in protect:
                halo[max(2 * (py0 - y0), 0):max(2 * (py1 - y0), 0), max(2 * (px0 - x0), 0):max(2 * (px1 - x0), 0)] = False
        under, den = nconv(m, (~halo).astype(np.float32), refill_sig)
        hf = ndi.gaussian_filter(halo.astype(np.float32), 0.8)[..., None]
        under = m * (1 - hf) + under * hf
    else:
        under = m
    out = under.copy()
    for it2, ag, an, col in groups:
        out = out * (1 - an[..., None]) + col * an[..., None]
    if gain:
        f1 = fin[y0:y1, x0:x1]
        for (it2, ag, an, col), inf in zip(groups, info):
            if gain is not True and inf['name'] not in gain: continue
            a1 = cv2.resize(an, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
            core1 = ndi.binary_erosion(a1 > 0.95, iterations=1)
            if core1.sum() < 6: continue
            o1 = cv2.resize(out, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
            k = float(np.clip(lum(f1)[core1].mean() / max(lum(o1)[core1].mean(), 1), 0.9, 1.12))
            if abs(k - 1) > 0.01:
                out = out * (1 - an[..., None]) + np.clip(col * k, 0, 255) * an[..., None]
            inf['gain'] = round(k, 3)
    return out, A_all, info
