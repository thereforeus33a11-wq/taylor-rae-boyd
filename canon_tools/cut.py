"""cut.py: CUT for rig2 (CANON_PLAN §4.1): label map in, soft-edge unmix, recomposite gate, hidden-part bookkeeping.

Ported from body2d_tools/split.py (edge model, quantised alpha solve), proof2.py (float and GPU gates) and atlas.py
(colour under alpha 0 is zeroed). The frame is whatever the base is (the new nude base's, or the face 2x page's);
nothing here knows about a particular picture.

Edge model, per band pixel (one partial upper part U over one opaque lower part D):
    p = a F + (1 - a) C_D
C_D is D's own colour next to p (a colour field of D's interior, or the known under-picture, or the flat background).
a starts at the projection of p on the line C_D -> F_est, is quantised to k/255, and raised one step at a time until
a F8 + (1 - a) C_D8 (both stored 8-bit) reproduces p within 0.5 per channel, so the saved layers composite back to the
base exactly (float) or within the GPU's per-step rounding. D keeps C_D8 at alpha 1 there, so it continues under the
soft edge. Where U's fitted share is under 0.1 and D is not the background, D takes p itself and U stays clear.

Functions
    split_labels(base, labels, names, bg)       -> {name: RGBA uint8 full frame}, stats
    unmix_over_known(dressed, under, mask)      -> RGBA uint8 full frame (a garment over a known base), stats
    recomposite(layers, canvas)                 -> float and GPU composites
    gate(layers, canvas, ref)                   -> {float, gpu, ok}: max 1 level, 0 px off by 2+, both
    merge_hidden(cut, paint, cover_above)       -> merged RGBA, stats (hidden paint kept only where covered)
    cover_above(layers, i)                      -> alpha coverage of the layers above layer i at rest
    joint_overlap(alpha, pivot, direction)      -> px the piece is painted past the joint along direction

Command line (the canon pass runs these where the art is; this branch has none):
    python3 cut.py split  --base B.png --labels L.npy --names names.json --bg 201,201,203 --out DIR
    python3 cut.py unmix  --dressed D.png --under U.png --mask M.png --out layer.png
    python3 cut.py gate   --ref R.png --bg 201,201,203 | --under U.png  LAYER.png ...   (back to front)
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy import ndimage

TOL = 0.5


def _box(m, win):
    return ndimage.uniform_filter(m.astype(np.float64), size=win, mode='constant') * win * win


def colour_field(img, m, wins=(5, 11, 25, 61)):
    """Mean colour of img over m around every pixel, at the smallest window that sees any of m (normalized box
    filter, as split.py's colour_field). Pixels no window reaches get the global mean of m."""
    H, W = m.shape
    out = np.zeros((H, W, 3))
    have = np.zeros((H, W), bool)
    for win in wins:
        c = _box(m, win)
        fill = (~have) & (c > 0.5)
        if fill.any():
            for ch in range(3):
                s = _box(np.where(m, img[..., ch], 0.0), win)
                out[..., ch][fill] = s[fill] / c[fill]
            have |= fill
    if (~have).any() and m.any():
        out[~have] = img[m].mean(0)
    return out


def pick_upper(p, cd, cands):
    """The upper colour estimate that explains p best on the line C_D -> F (split.py's line-art case: at an outlined
    edge the upper colour next to the background is the ink, not the fill). cands: list of (n, 3) arrays, or None."""
    best = None
    best_r = None
    for F in cands:
        if F is None:
            continue
        d = F - cd
        dd = (d * d).sum(1)
        a = np.clip(np.where(dd > 16, ((p - cd) * d).sum(1) / np.maximum(dd, 1e-9), 1.0), 0, 1)
        r = np.abs(p - (a[:, None] * F + (1 - a)[:, None] * cd)).sum(1)
        if best is None:
            best, best_r = F.copy(), r
        else:
            w = r < best_r
            best[w] = F[w]
            best_r = np.minimum(r, best_r)
    return best


def solve_alpha(p, cd, fest, lower_takes=None):
    """Vectorised quantised alpha solve. p, cd, fest: (n, 3) float (cd already 8-bit values).
    Returns (a8 uint8 (n,), F8 uint8 (n, 3), lower_takes bool (n,)): where lower_takes, the lower part takes p and
    the upper is clear."""
    n = len(p)
    d = fest - cd
    dd = (d * d).sum(1)
    a0 = np.where(dd > 16, ((p - cd) * d).sum(1) / np.maximum(dd, 1e-9), 1.0)
    a0 = np.clip(a0, 0, 1)
    lt = np.zeros(n, bool) if lower_takes is None else lower_takes & (a0 < 0.1)
    k = np.floor(a0 * 255).astype(np.int32)
    a8 = np.zeros(n, np.uint8)
    f8 = np.zeros((n, 3), np.uint8)
    todo = ~lt
    # a = 0 works where p already equals C_D
    z = todo & (np.abs(p - cd).max(1) <= TOL)
    todo &= ~z
    k = np.maximum(k, 1)
    for _ in range(256):
        if not todo.any():
            break
        idx = np.nonzero(todo)[0]
        a = k[idx] / 255.0
        F = np.clip(np.round((p[idx] - (1 - a)[:, None] * cd[idx]) / a[:, None]), 0, 255)
        ok = (np.abs(a[:, None] * F + (1 - a)[:, None] * cd[idx] - p[idx]) <= TOL + 1e-9).all(1)
        good = idx[ok]
        a8[good] = k[good]
        f8[good] = F[ok]
        todo[good] = False
        k[idx[~ok]] += 1
        k = np.minimum(k, 255)
    assert not todo.any(), 'alpha solve did not converge'
    return a8, f8, lt


def _zero_clear(a):
    a[a[..., 3] == 0] = 0
    return a


def split_labels(base, labels, names, bg, halo_dist=16, ink_drop=30):
    """Cut a hard label map into soft-edged layers that recomposite to base.

    base: (H, W, 3) uint8. labels: (H, W) int, -1 = background, else an index into names (names in z order, back to
    front). bg: the flat background colour (3 ints). ink_drop: how much darker than a part's fill counts as its
    ink (outline), the second upper-colour candidate at an edge. Returns ({name: RGBA uint8 full frame}, stats)."""
    P = base.astype(np.float64)
    H, W = labels.shape
    bgc = np.array(bg, np.float64)
    Z = labels.astype(np.int32)                      # z rank = index in names; -1 = bg
    pad = np.pad(Z, 1, constant_values=-1)
    padn = np.pad(Z, 1, constant_values=10 ** 6)
    zmax, zmin, lower = Z.copy(), Z.copy(), np.full((H, W), -2, np.int32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            nb = pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
            zmax = np.maximum(zmax, nb)
            zmin = np.minimum(zmin, padn[1 + dy:1 + dy + H, 1 + dx:1 + dx + W])
            lower = np.maximum(lower, np.where(nb < Z, nb, -2))
    band = zmax != zmin
    U = np.where(Z < zmax, zmax, Z)
    D = np.where(Z < zmax, Z, lower)
    D[band & (D == -2)] = -1
    # background pixels off the flat colour that touch no part: soft edge of the nearest part
    figure = Z >= 0
    off_bg = (~figure) & (np.abs(P - bgc).max(2) > 1) & ~band
    stats = {}
    if figure.any():
        dist, (iy, ix) = ndimage.distance_transform_edt(~figure, return_indices=True)
        near = Z[iy, ix]
        ring = off_bg & (dist <= halo_dist)
        band |= ring
        U[ring] = near[ring]
        D[ring] = -1
        stats['far_off_bg_px'] = int((off_bg & (dist > halo_dist)).sum())
    # pixels in the band whose upper is the background itself (U == -1) are plain background
    band &= U >= 0
    interior = figure & ~band
    fields = {}
    lines = {}
    luma = P @ np.array([0.299, 0.587, 0.114])
    for i, n in enumerate(names):
        m = interior & (Z == i)
        fields[i] = colour_field(P, m) if m.any() else None
        if fields[i] is not None:
            dark = (Z == i) & (luma < fields[i] @ np.array([0.299, 0.587, 0.114]) - ink_drop)
            lines[i] = colour_field(P, dark) if dark.sum() >= 4 else None
        else:
            lines[i] = None
    layers = {n: np.zeros((H, W, 4), np.uint8) for n in names}
    for i, n in enumerate(names):
        m = interior & (Z == i)
        layers[n][m, :3] = base[m]
        layers[n][m, 3] = 255
    ys, xs = np.nonzero(band)
    u, d = U[ys, xs], D[ys, xs]
    p = P[ys, xs]
    cd = np.zeros((len(ys), 3))
    fest = np.zeros((len(ys), 3))
    fink = np.zeros((len(ys), 3))
    for i in range(len(names)):
        fi = fields[i]
        mu, md = u == i, d == i
        if fi is not None:
            fest[mu] = fi[ys[mu], xs[mu]]
            fink[mu] = (lines[i] if lines[i] is not None else fi)[ys[mu], xs[mu]]
            cd[md] = fi[ys[md], xs[md]]
        else:
            fest[mu] = p[mu]
            fink[mu] = p[mu]
            cd[md] = p[md]
    cd[d == -1] = bgc
    cd = np.clip(np.round(cd), 0, 255)
    fest = pick_upper(p, cd, [fest, fink])
    a8, f8, lt = solve_alpha(p, cd, fest, lower_takes=(d >= 0))
    for i, n in enumerate(names):
        L = layers[n]
        mu = (u == i) & ~lt & (a8 > 0)
        L[ys[mu], xs[mu], :3] = f8[mu]
        L[ys[mu], xs[mu], 3] = a8[mu]
        md = d == i
        keep = md & ~lt
        L[ys[keep], xs[keep], :3] = cd[keep].astype(np.uint8)
        L[ys[keep], xs[keep], 3] = 255
        took = md & lt
        L[ys[took], xs[took], :3] = base[ys[took], xs[took]]
        L[ys[took], xs[took], 3] = 255
    for n in names:
        _zero_clear(layers[n])
    stats.update(band_px=int(band.sum()), lower_takes_px=int(lt.sum()),
                 soft_px=int(((a8 > 0) & (a8 < 255) & ~lt).sum()))
    return layers, stats


def unmix_over_known(dressed, under, mask, grow=2):
    """Alpha of one layer (a garment) over a known under-picture (the nude base). dressed, under: (H, W, 3) uint8;
    mask: (H, W) bool, the garment's hard label (where it is the top). Returns (RGBA uint8 full frame, stats); the
    layer over `under` reproduces `dressed`."""
    P = dressed.astype(np.float64)
    B = under.astype(np.float64)
    st = ndimage.generate_binary_structure(2, 2)
    inner = ndimage.binary_erosion(mask, st, iterations=1)
    near = ndimage.binary_dilation(mask, st, iterations=grow)
    differs = np.abs(P - B).max(2) > TOL
    band = (near & ~inner) & (differs | mask)
    out = np.zeros(dressed.shape[:2] + (4,), np.uint8)
    core = inner & ~band
    out[core, :3] = dressed[core]
    out[core, 3] = 255
    field = colour_field(P, inner if inner.any() else mask)
    ys, xs = np.nonzero(band)
    a8, f8, _ = solve_alpha(P[ys, xs], B[ys, xs], field[ys, xs])
    out[ys, xs, :3] = f8
    out[ys, xs, 3] = a8
    _zero_clear(out)
    unexplained = differs & ~near
    return out, dict(band_px=int(band.sum()), core_px=int(core.sum()), unexplained_px=int(unexplained.sum()))


def recomposite(layers, canvas):
    """layers: list of RGBA uint8 full frame, back to front; canvas: (3,) bg colour or (H, W, 3) under-picture.
    Returns (float composite rounded once, GPU composite rounded per step), both int32 (H, W, 3)."""
    H, W = layers[0].shape[:2]
    base = np.broadcast_to(np.asarray(canvas, np.float64), (H, W, 3))
    comp = base.copy()
    gpu = np.round(base.copy())
    for L in layers:
        a = L[..., 3:4].astype(np.float64) / 255.0
        rgb = L[..., :3].astype(np.float64)
        comp = comp * (1 - a) + rgb * a
        gpu = np.round(rgb * a + gpu * (1 - a))
    return np.round(comp).astype(np.int32), gpu.astype(np.int32)


def gate(layers, canvas, ref, max_level=1):
    """The recomposite gate (fails closed): both composites within max_level of ref per channel, 0 px off by 2+."""
    ref = np.asarray(ref).astype(np.int32)
    res = {}
    ok = True
    for name, c in zip(('float', 'gpu'), recomposite(layers, canvas)):
        dm = np.abs(c - ref).max(2)
        r = dict(max_abs_diff=int(dm.max()), px_off_by_1=int((dm == 1).sum()), px_off_by_2_or_more=int((dm >= 2).sum()))
        r['ok'] = r['max_abs_diff'] <= max_level and r['px_off_by_2_or_more'] == 0
        ok &= r['ok']
        res[name] = r
    res['ok'] = bool(ok)
    return res


def cover_above(layers, i):
    """Alpha coverage (0..1 float) of layers[i+1:] composited (straight alpha, back to front)."""
    H, W = layers[0].shape[:2]
    cov = np.zeros((H, W))
    for L in layers[i + 1:]:
        a = L[..., 3].astype(np.float64) / 255.0
        cov = a + cov * (1 - a)
    return cov


def merge_hidden(cut, paint, cover):
    """Hidden-part bookkeeping: add PAINT's continuation of a piece (paint, RGBA uint8) to its cut (RGBA uint8) only
    where the layers above cover it fully at rest (cover >= 254.5/255), so the rest composite is unchanged.
    Painted pixels that would show are left out and counted as leaks. Returns (merged RGBA uint8, stats)."""
    have = cut[..., 3] > 0
    want = (paint[..., 3] > 0) & ~have
    hidden = want & (cover >= 254.5 / 255)
    leak = want & ~hidden
    out = cut.copy()
    out[hidden] = paint[hidden]
    _zero_clear(out)
    return out, dict(hidden_px=int(hidden.sum()), leak_px=int(leak.sum()), cut_px=int(have.sum()))


def hidden_report(layers, names, rest_visible):
    """Per piece: alpha px, px that show at rest, px painted but covered at rest. rest_visible: {name: bool};
    a piece with rest_visible False must have alpha (it is present) and is left out of the rest composite."""
    vis = [layers[n] for n in names if rest_visible.get(n, True)]
    vnames = [n for n in names if rest_visible.get(n, True)]
    rep = {}
    for k, n in enumerate(vnames):
        a = vis[k][..., 3] > 0
        cov = cover_above(vis, k)
        rep[n] = dict(alpha_px=int(a.sum()), shows_px=int((a & (cov < 254.5 / 255)).sum()),
                      covered_px=int((a & (cov >= 254.5 / 255)).sum()), rest_visible=True)
    for n in names:
        if not rest_visible.get(n, True):
            rep[n] = dict(alpha_px=int((layers[n][..., 3] > 0).sum()), shows_px=0, covered_px=0, rest_visible=False,
                          present=bool((layers[n][..., 3] > 0).any()))
    return rep


def joint_overlap(alpha, pivot, direction, lateral=None):
    """How far (px) a piece is painted past a joint: the largest projection of its alpha > 0 pixel centres beyond the
    pivot along `direction` (a vector pointing past the joint, away from the piece's own bone). lateral limits the
    pixels counted to those within that distance of the line through the pivot along direction."""
    ys, xs = np.nonzero(alpha > 0)
    if not len(xs):
        return 0.0
    d = np.asarray(direction, np.float64)
    d = d / np.linalg.norm(d)
    rx, ry = xs + 0.5 - pivot[0], ys + 0.5 - pivot[1]
    t = rx * d[0] + ry * d[1]
    if lateral is not None:
        s = np.abs(-rx * d[1] + ry * d[0])
        t = t[s <= lateral]
    return float(max(0.0, t.max())) if len(t) else 0.0


def crop_box(alpha, cell, frame, pad=1):
    """frameRect [x, y, w, h] around alpha > 0 grown by pad, w and h rounded up to a multiple of cell, kept inside
    frame (W, H) by moving the origin, so a mesh of whole cells fits it."""
    ys, xs = np.nonzero(alpha > 0)
    W, H = frame
    x0, y0 = int(xs.min()) - pad, int(ys.min()) - pad
    x1, y1 = int(xs.max()) + 1 + pad, int(ys.max()) + 1 + pad
    w = -(-(x1 - x0) // cell) * cell
    h = -(-(y1 - y0) // cell) * cell
    if w > W or h > H:
        raise ValueError('piece larger than the frame in whole cells')
    x0 = min(max(x0, 0), W - w)
    y0 = min(max(y0, 0), H - h)
    return [x0, y0, w, h]


def _load_rgb(p):
    from PIL import Image
    with Image.open(p) as im:
        return np.asarray(im.convert('RGB'))


def _load_rgba(p):
    from PIL import Image
    with Image.open(p) as im:
        return np.asarray(im.convert('RGBA')).copy()


def _save_rgba(p, a):
    from PIL import Image
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    Image.fromarray(a, 'RGBA').save(p, format='PNG')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('split')
    s.add_argument('--base', required=True)
    s.add_argument('--labels', required=True, help='.npy int map, -1 = background, else an index into names')
    s.add_argument('--names', required=True, help='JSON list of part names, back to front')
    s.add_argument('--bg', required=True)
    s.add_argument('--out', required=True)
    u = sub.add_parser('unmix')
    u.add_argument('--dressed', required=True)
    u.add_argument('--under', required=True)
    u.add_argument('--mask', required=True, help='PNG, nonzero = the layer is the top there')
    u.add_argument('--out', required=True)
    g = sub.add_parser('gate')
    g.add_argument('--ref', required=True)
    g.add_argument('--bg')
    g.add_argument('--under')
    g.add_argument('layers', nargs='+')
    o = ap.parse_args(argv)
    if o.cmd == 'split':
        base = _load_rgb(o.base)
        labels = np.load(o.labels)
        with open(o.names) as f:
            names = json.load(f)
        bg = [int(x) for x in o.bg.split(',')]
        layers, st = split_labels(base, labels, names, bg)
        for n in names:
            _save_rgba(os.path.join(o.out, n + '.png'), layers[n])
        res = dict(stats=st, gate=gate([layers[n] for n in names], bg, base))
        print(json.dumps(res))
        return 0 if res['gate']['ok'] else 1
    if o.cmd == 'unmix':
        from PIL import Image
        with Image.open(o.mask) as im:
            mask = np.asarray(im.convert('L')) > 0
        dressed, under = _load_rgb(o.dressed), _load_rgb(o.under)
        L, st = unmix_over_known(dressed, under, mask)
        _save_rgba(o.out, L)
        res = dict(stats=st, gate=gate([L], under, dressed))
        print(json.dumps(res))
        return 0 if res['gate']['ok'] else 1
    ref = _load_rgb(o.ref)
    canvas = _load_rgb(o.under) if o.under else [int(x) for x in o.bg.split(',')]
    res = gate([_load_rgba(p) for p in o.layers], canvas, ref)
    print(json.dumps(res))
    return 0 if res['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
