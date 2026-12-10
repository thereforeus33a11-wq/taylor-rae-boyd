#!/usr/bin/env python3
"""render.py - artist B front head: landmark warp of v14's own pixels.

Steps (both images, same field):
 1. lift.py: lift freckle dots, nose marks and mouth line off v14 (delta layers);
    v14_clean = v14 with those marks replaced by the local skin colour.
 2. warp.py: warp v14_clean with the backward TPS field at 4x (Lanczos up,
    cubic remap, Lanczos down), then edge-limited re-sharpening clamped to each
    pixel's v14 input range (no halos).
 3. Paste the mouth (rigid: levelled, centred; 4x resample + clamped sharpen),
    the nose (whole-pixel shift, exact v14 pixels), the freckle dots (each dot's
    exact v14 delta at a whole-pixel position given by the forward field).
 4. jaw.py: remove the black wedge, rebuild the image-right jaw as the mirror of
    the clean image-left jaw (v14 pixels), with a fitted stroke where the
    image-left side is hidden by the lock.
 5. visor.py (clothed only): level and centre the visor.
 6. Composite inside the allowed mask only.
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
from warp import warp4x, el_sharpen
from lift import lift_all, skinish
import build_field as BF

SHARP_AMT = float(os.environ.get('SHARP_AMT', '0.35'))
NOSE_OFF = (10, -1)          # whole-pixel nose shift (tip 789.5 -> 799.5)


def field():
    f = np.load(os.path.join(WORK, 'field.npz'))
    return f['back'], f['fwd']


# The image-left iris reads 26.3 px wide after the de-roll (its lid clip turns with it),
# the image-right one 27.8 px. A 3.5 % horizontal stretch about the left iris centre
# (full inside r0, fading to none at r1) evens them. Horizontal only, so the lid lines
# slide along themselves and the eye opening height does not change. It is composed
# into the backward field, so the iris is still resampled once.
IRIS_L_C = (749.2, 270.6)     # left iris centre in the output frame
IRIS_L_S = float(os.environ.get('IRIS_L_S', '1.035'))
IRIS_L_R = (13.0, 20.0)


def iris_scale(B, c=IRIS_L_C, s=IRIS_L_S, r=IRIS_L_R):
    if abs(s - 1.0) < 1e-6:
        return B
    x0, y0 = CROP[0], CROP[1]
    H, W = B.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    px, py = xx + x0, yy + y0
    dx, dy = px - c[0], py - c[1]
    rr = np.hypot(dx, dy)
    t = np.clip((rr - r[0]) / (r[1] - r[0]), 0, 1)
    t = t * t * (3 - 2 * t)
    se = s + (1.0 - s) * t
    qx, qy = c[0] + dx / se, py                      # point in the main-warped frame
    Bq = np.stack([ndi.map_coordinates(B[..., k], [qy - y0, qx - x0], order=1, mode='nearest')
                   for k in range(2)], -1)
    out = B.copy()
    sel = rr < r[1] + 1
    out[sel, 0] = (qx + Bq[..., 0] - px)[sel]
    out[sel, 1] = (qy + Bq[..., 1] - py)[sel]
    return out


def fwd_at(F, p):
    x0, y0 = CROP[0], CROP[1]
    return np.array([ndi.map_coordinates(F[..., k], [[p[1] - y0], [p[0] - x0]], order=1)[0] for k in range(2)])


def render_mouth(delta, sc=4):
    """Rigid transform of the mouth delta layer at 4x, Lanczos down, clamped sharpen."""
    x0, y0, x1, y1 = 760, 330, 860, 385
    win = delta[y0:y1, x0:x1].astype(np.float32)
    up = cv2.resize(win, ((x1 - x0) * sc, (y1 - y0) * sc), interpolation=cv2.INTER_LANCZOS4)
    # target window = same box; source of each target pixel = inverse mouth transform
    H, W = y1 - y0, x1 - x0
    ty, tx = np.mgrid[0:H * sc, 0:W * sc].astype(np.float64)
    tx = (tx + 0.5) / sc - 0.5 + x0
    ty = (ty + 0.5) / sc - 0.5 + y0
    a = math.radians(-BF.MOUTH_ROT)
    rx, ry = tx - BF.MOUTH_TC[0], ty - BF.MOUTH_TC[1]
    sx = BF.MOUTH_C[0] + rx * math.cos(a) - ry * math.sin(a)
    sy = BF.MOUTH_C[1] + rx * math.sin(a) + ry * math.cos(a)
    mx = (((sx - x0) + 0.5) * sc - 0.5).astype(np.float32)
    my = (((sy - y0) + 0.5) * sc - 0.5).astype(np.float32)
    w4 = cv2.remap(up, mx, my, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out = np.stack([np.asarray(Image.fromarray(w4[..., k]).resize((W, H), Image.LANCZOS)) for k in range(3)], -1)
    out = out.astype(np.float64)
    # local input range at 1x (source neighbourhood of each target pixel)
    ty1, tx1 = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    rx, ry = tx1 - BF.MOUTH_TC[0], ty1 - BF.MOUTH_TC[1]
    sx1 = BF.MOUTH_C[0] + rx * math.cos(a) - ry * math.sin(a) - x0
    sy1 = BF.MOUTH_C[1] + rx * math.sin(a) + ry * math.cos(a) - y0
    lo = ndi.minimum_filter(win, size=(3, 3, 1)); hi = ndi.maximum_filter(win, size=(3, 3, 1))
    LO = np.min([cv2.remap(lo, (np.floor(sx1) + dx).astype(np.float32), (np.floor(sy1) + dy).astype(np.float32),
                           cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                 for dx in (0, 1) for dy in (0, 1)], 0)
    HI = np.max([cv2.remap(hi, (np.floor(sx1) + dx).astype(np.float32), (np.floor(sy1) + dy).astype(np.float32),
                           cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                 for dx in (0, 1) for dy in (0, 1)], 0)
    out = el_sharpen(out, LO, HI, 0.8, SHARP_AMT)
    full = np.zeros_like(delta)
    full[y0:y1, x0:x1] = out
    return full


NOSE_ZONE = (785, 284, 816, 316)      # v14 dots on the nose bridge move half with the nose
SEARCH = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1),
          (2, 0), (-2, 0), (0, 2), (0, -2), (2, 1), (-2, -1), (1, 2), (-1, -2), (2, -1), (-2, 1),
          (3, 0), (-3, 0), (0, 3), (0, -3)]


def dot_target(d, F):
    c = np.array([d['x'], d['y']])
    f = fwd_at(F, c)
    z = NOSE_ZONE
    if z[0] <= c[0] <= z[2] and z[1] <= c[1] <= z[3]:
        f = 0.5 * f + 0.5 * np.array(NOSE_OFF, float)
    return c + f


def stamp(out, ys, xs, o, delta, ok, taken):
    """Paste a dot's exact v14 delta at whole-pixel offset o (searching nearby free skin)."""
    for dx, dy in SEARCH:
        oy, ox = ys + o[1] + dy, xs + o[0] + dx
        if ok[oy, ox].all() and not taken[oy, ox].any():
            out[oy, ox] = out[oy, ox] + delta
            tk = np.zeros_like(taken); tk[oy, ox] = True
            taken |= ndi.binary_dilation(tk, iterations=1)
            return (int(o[0] + dx), int(o[1] + dy))
    return None


def paste_dots(out, a, clean, L, F, ok, taken, log):
    lab = L['dot_lab']
    placed = 0
    for d in sorted(L['dots'], key=lambda d: -d['contrast']):      # strong dots first
        m = lab == d['id']
        ys, xs = np.nonzero(m)
        if len(ys) == 0:
            continue
        c = np.array([d['x'], d['y']])
        o = np.round(dot_target(d, F) - c).astype(int)
        r = stamp(out, ys, xs, o, a[ys, xs] - clean[ys, xs], ok, taken)
        if r is None:
            log.append(dict(dot=d['id'], x=d['x'], y=d['y'], skipped=True))
            continue
        placed += 1
        log.append(dict(dot=d['id'], x=d['x'], y=d['y'], nx=d['x'] + r[0], ny=d['y'] + r[1]))
    return placed


def topup_dots(out, a, clean, L, F, ok, taken, log, want=None, seed=7):
    """If qgate's detector finds fewer dots than v14, add single copies of v14's own strong
    dots at free skin spots near where v14's dots map to (so the band keeps its shape).
    Each source dot is reused at most once; no pattern is copied."""
    sys.path.insert(0, os.path.join(FRONT, 'tools'))
    import qgate
    ref = qgate.freckles(a)
    want = want or ref['count'] + int(os.environ.get('TOPUP_PLUS', '5'))
    rng = np.random.default_rng(seed)
    lab = L['dot_lab']
    srcs = [d for d in sorted(L['dots'], key=lambda d: -d['contrast']) if 2 <= d['area'] <= 10]
    anchors = [dot_target(d, F) for d in ref['dots'] if d['y'] < 330]
    added = []
    qok = ok & ~ndi.binary_dilation(~skinish(out), iterations=4)
    i = 0
    tries = 0
    while qgate.freckles(out)['count'] < want and i < len(srcs) and tries < 2000:
        tries += 1
        d = srcs[i]
        m = lab == d['id']
        ys, xs = np.nonzero(m)
        c = anchors[rng.integers(len(anchors))]
        p = c + rng.uniform(-6, 6, 2)
        o = np.round(p - np.array([d['x'], d['y']])).astype(int)
        oy, ox = ys + o[1], xs + o[0]
        if not (qok[oy, ox].all() and not taken[oy, ox].any()):
            continue
        out[oy, ox] = out[oy, ox] + (a[ys, xs] - clean[ys, xs])
        tk = np.zeros_like(taken); tk[oy, ox] = True
        taken |= ndi.binary_dilation(tk, iterations=2)
        added.append(dict(src=d['id'], x=float(d['x'] + o[0]), y=float(d['y'] + o[1])))
        i += 1
    log.append(dict(topup=added))
    return len(added)


# F step 4: liner wing tips. In the output they sit at L (697, 251.3) and R (903, 255.3), 4 px apart
# in height (1.1 deg). The outer wing triangle only is moved: L down WING px, R up WING px, full on
# the tip (x 694-702 / 898-906), fading to nothing at the eye's outer corner (x 718 / 880) and
# just past the tip, and over 8 rows above and below the wing. The opening and iris do not move.
# Composed into the backward field, so the eye is still resampled only once.
WING = float(os.environ.get('WING', '2.0'))
WING_ROWS = (242.0, 266.0, 8.0)


def _ss(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def wing_dy(px, py, s=None):
    """Forward vertical displacement of the wing warp at output points (px, py)."""
    s = WING if s is None else s
    gy = _ss((py - (WING_ROWS[0] - WING_ROWS[2])) / WING_ROWS[2]) * _ss(((WING_ROWS[1] + WING_ROWS[2]) - py) / WING_ROWS[2])
    wl = _ss((718.0 - px) / 16.0) * _ss((px - 686.0) / 8.0)
    wr = _ss((px - 880.0) / 16.0) * _ss((914.0 - px) / 8.0)
    return s * gy * (wl - wr)


def wing_level(B):
    if abs(WING) < 1e-6:
        return B
    x0, y0 = CROP[0], CROP[1]
    H, W = B.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    px, py = xx + x0, yy + y0
    d = wing_dy(px, py)
    sel = np.abs(d) > 1e-4
    qx, qy = px, py - d                         # point in the main-warped frame
    Bq = np.stack([ndi.map_coordinates(B[..., k], [qy - y0, qx - x0], order=1, mode='nearest')
                   for k in range(2)], -1)
    out = B.copy()
    out[sel, 0] = (qx + Bq[..., 0] - px)[sel]
    out[sel, 1] = (qy + Bq[..., 1] - py)[sel]
    return out


def render(path, kind, B, F, do_jaw=True, do_visor=True, alt=None):
    a = load(path)
    clean, L = lift_all(a)
    x0, y0, x1, y1 = CROP
    vinfo = {}
    B = iris_scale(B)
    B = wing_level(B)
    if do_visor and kind == 'clothed':
        import visor
        B = visor.compose(B, F, vinfo)
    M = mask()
    Mc = M[y0:y1, x0:x1]
    w, lo, hi = warp4x(clean, B)
    w = el_sharpen(w, lo, hi, 0.8, SHARP_AMT)
    mag = np.hypot(B[..., 0], B[..., 1])
    wt = (np.clip((mag - 0.02) / 0.2, 0, 1) * Mc)[..., None]
    out = a.copy()
    out[y0:y1, x0:x1] = clean[y0:y1, x0:x1] * (1 - wt) + w * wt
    # where nothing moved, put back the exact v14 pixels (including marks never lifted)
    still = (mag <= 0.02) | ~Mc
    oc = out[y0:y1, x0:x1]
    oc[still] = a[y0:y1, x0:x1][still]
    out[y0:y1, x0:x1] = oc
    # mouth
    dm = (a - clean) * L['mouth'][..., None]
    out += render_mouth(dm)
    # nose: exact pixels, whole-pixel shift
    ys, xs = np.nonzero(L['nose'])
    out[ys + NOSE_OFF[1], xs + NOSE_OFF[0]] += (a[ys, xs] - clean[ys, xs])
    # freckles
    taken = np.zeros(M.shape, bool)
    taken[ys + NOSE_OFF[1], xs + NOSE_OFF[0]] = True
    taken |= ndi.binary_dilation(np.abs(render_mouth(dm)).max(-1) > 3, iterations=2)
    taken = ndi.binary_dilation(taken, iterations=1)
    sk = skinish(out) & ~ndi.binary_dilation(luma(out) < 90, iterations=1)
    log = []
    n = paste_dots(out, a, clean, L, F, sk, taken, log)
    nt = topup_dots(out, a, clean, L, F, sk, taken, log)
    info = dict(kind=kind, dots_lifted=len(L['dots']), dots_placed=n, dots_topup=nt, dots_log=log)
    if do_jaw:
        import jaw2 as jaw
        out, jinfo = jaw.rebuild(out, a, kind)
        info['jaw'] = jinfo
    if vinfo:
        import visor
        out = visor.mirror_right_half(out, vinfo, alt=alt, old_fp=visor.old_footprint(B))
        info['visor'] = vinfo
    # composite inside the allowed mask only
    final = a.copy()
    final[M] = out[M]
    final, nh = dehalo(final, a, M)
    info['dehalo_px'] = nh
    return final, info


def dehalo(img, a, M, box=(619, 0, 1023, 486), cap=204.0):
    """F: the head contour moved, and resampling its outer edge can leave pixels lighter than the
    flat grey background (201.4 +- 1) just outside the ink. An anti-aliased edge pixel lies between
    ink and background, never above it. So on the outer background side, within 2 px of ink, a
    changed pixel's channels are capped at 204 (the background's own maximum). v14's own pixels
    are left alone."""
    x0, y0, x1, y1 = box
    s = img[y0:y1, x0:x1]
    Y = luma(s)
    sat = s.max(-1) - s.min(-1)
    greyish = (np.abs(s - 201.4).max(-1) <= 10) | ((sat < 12) & (Y > 196))
    lab, n = ndi.label(greyish)
    seeds = set(lab[0, :5].tolist() + lab[0, -5:].tolist() + lab[:5, 0].tolist() + lab[:5, -1].tolist()) - {0}
    outer = np.isin(lab, list(seeds))
    changed = np.abs(np.round(s) - a[y0:y1, x0:x1]).max(-1) > 0
    h = outer & (s.max(-1) > cap) & ndi.binary_dilation(Y < 90, iterations=2) & changed & M[y0:y1, x0:x1]
    s = s.copy()
    s[h] = np.minimum(s[h], cap)
    out = img.copy()
    out[y0:y1, x0:x1] = s
    return out, int(h.sum())


def main():
    B, F = field()
    tag = os.environ.get('TAG', 'v16face')
    do_jaw = os.environ.get('NOJAW') != '1'
    do_visor = os.environ.get('NOVISOR') != '1'
    alt = None
    M = mask()
    for kind, path in (('bare', V14B), ('clothed', V14C)):
        img, info = render(path, kind, B, F, do_jaw, do_visor, alt=alt)
        if kind == 'clothed' and do_visor and os.environ.get('B_CLOTHED') != '1':
            # F step 5: clothed = the finished bare head + shadow band + visor layer
            import clothed
            save(img, os.path.join(WORK, 'clothed_render_%s.png' % tag))
            comp, cinfo = clothed.compose(alt, img)
            np.save(os.path.join(WORK, 'visor_alpha_%s.npy' % tag), cinfo.pop('alpha').astype(np.float32))
            np.save(os.path.join(WORK, 'shadow_%s.npy' % tag), cinfo.pop('shadow').astype(np.float32))
            v14c = load(V14C)
            img = v14c.copy()
            img[M] = comp[M]
            info['clothed_compose'] = cinfo
        alt = img
        outp = os.path.join(BDIR if tag == 'v16face' else WORK, '%s_%s.png' % (kind, tag))
        save(img, outp)
        jsave(info, os.path.join(WORK, 'render_%s_%s.json' % (kind, tag)))
        print(kind, '->', outp, 'dots placed %d / %d' % (info['dots_placed'], info['dots_lifted']))


if __name__ == '__main__':
    main()
