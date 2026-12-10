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
    split_labels(base, labels, names, bg)       -> {name: RGBA uint8 full frame, or Crop with crop=True}, stats
    unmix_over_known(dressed, under, mask)      -> RGBA uint8 full frame (a garment over a known base), stats
    recomposite(layers, canvas)                 -> float and GPU composites
    gate(layers, canvas, ref)                   -> {float, gpu, ok}: max 1 level, 0 px off by 2+, both
    merge_hidden(cut, paint, cover_above)       -> merged RGBA, stats (hidden paint kept only where covered)
    cover_above(layers, i)                      -> alpha coverage of the layers above layer i at rest
    joint_overlap(alpha, pivot, direction)      -> px the piece is painted past the joint along direction

Command line (the canon pass runs these where the art is; this branch has none):
    python3 cut.py split  --base B.png --labels L.npy --names names.json --bg 201,201,203 --out DIR
                          [--halo-dist PX (from the measured edge width)] [--max-band-frac 0.10]
    python3 cut.py unmix  --dressed D.png --under U.png --mask M.png --out layer.png
    python3 cut.py gate   --ref R.png --bg 201,201,203 | --under U.png  LAYER.png ...   (back to front)
"""
import argparse
import json
import os
import re
import sys
import warnings

import numpy as np
from scipy import ndimage

TOL = 0.5


# A cut with more parts than this gets a CutWarning (never a refusal): split time grows with the part count
# (about 6 s for 17 parts, about 38 s for 3000 parts, at master size). Pass max_parts to change it.
MAX_PARTS = 1000
MAX_BAND_PX = 3000000   # absolute band cap: a frame-filling backdrop part must not dodge the share cap
GROW = 31            # half the largest colour-field window (61) plus 1: a crop this much past what it serves
STRIP = 512          # rows per strip when compositing a whole frame
NAME_RE = r'^[a-z][A-Za-z0-9_]*$'


class CutError(ValueError):
    pass


class CutWarning(UserWarning):
    pass


def band_guard(band_px, ref_px, max_band_frac, max_band_px=MAX_BAND_PX, what='figure', source='label map'):
    """Raise CutError when a soft-edge band is over max_band_frac of ref_px, or over max_band_px pixels in all (so a
    backdrop part that fills the frame cannot make a huge band look like a small share)."""
    if ref_px and band_px > max_band_frac * ref_px:
        raise CutError('band of %d px is %.1f%% of the %s (%d px), over max_band_frac %.2f: the %s is too '
                       'noisy to cut' % (band_px, 100.0 * band_px / ref_px, what, ref_px, max_band_frac, source))
    if band_px > max_band_px:
        raise CutError('band of %d px is over max_band_px %d (the %s is %d px): the %s is too noisy to cut'
                       % (band_px, max_band_px, what, ref_px, source))


def _box(m, win):
    return ndimage.uniform_filter(m.astype(np.float32), size=win, mode='constant') * np.float32(win * win)


def colour_field(img, m, wins=(5, 11, 25, 61), fallback=None):
    """Mean colour of img over m around every pixel, at the smallest window that sees any of m (normalized box
    filter, as split.py's colour_field). float32. Pixels no window reaches get `fallback` (default: the mean of
    img over m). Call it on a crop: memory is O(crop)."""
    H, W = m.shape
    out = np.zeros((H, W, 3), np.float32)
    have = np.zeros((H, W), bool)
    for win in wins:
        c = _box(m, win)
        fill = (~have) & (c > 0.5)
        if fill.any():
            for ch in range(3):
                s = _box(np.where(m, img[..., ch], 0).astype(np.float32), win)
                out[..., ch][fill] = s[fill] / c[fill]
                del s
            have |= fill
        del c, fill
    if (~have).any():
        if fallback is None and m.any():
            fallback = img[m].astype(np.float64).mean(0)
        if fallback is not None:
            out[~have] = fallback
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


def solve_alpha(p, cd, fest, lower_takes=None, a_min=None):
    """Vectorised quantised alpha solve. p, cd, fest: (n, 3) float (cd already 8-bit values).
    a_min: optional (n,) uint8 lower bound on the alpha step (unmix_over_known keeps a garment's own rim >= 1).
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
    # a = 0 works where p already equals C_D (unless a floor says otherwise)
    z = todo & (np.abs(p - cd).max(1) <= TOL)
    if a_min is not None:
        z &= a_min == 0
        k = np.maximum(k, a_min.astype(np.int32))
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
    if todo.any():
        raise CutError('alpha solve did not converge at %d px' % int(todo.sum()))
    return a8, f8, lt


def _zero_clear(a):
    a[a[..., 3] == 0] = 0
    return a


# ------------------------------------------------------------------------------------------- cropped layers
class Crop:
    """A layer stored as its bounding crop: x0, y0 and an RGBA uint8 array, inside a frame of (W, H)."""
    __slots__ = ('x0', 'y0', 'rgba', 'frame')

    def __init__(self, x0, y0, rgba, frame):
        self.x0, self.y0, self.rgba, self.frame = int(x0), int(y0), rgba, (int(frame[0]), int(frame[1]))

    def full(self):
        W, H = self.frame
        out = np.zeros((H, W, 4), np.uint8)
        h, w = self.rgba.shape[:2]
        out[self.y0:self.y0 + h, self.x0:self.x0 + w] = self.rgba
        return out

    def box(self):
        h, w = self.rgba.shape[:2]
        return self.x0, self.y0, self.x0 + w, self.y0 + h

    def region(self, x0, y0, x1, y1):
        """The layer over the frame box [x0, x1) x [y0, y1) as an RGBA array, zero outside the crop."""
        out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        cx0, cy0, cx1, cy1 = self.box()
        a0, b0, a1, b1 = max(x0, cx0), max(y0, cy0), min(x1, cx1), min(y1, cy1)
        if a0 < a1 and b0 < b1:
            out[b0 - y0:b1 - y0, a0 - x0:a1 - x0] = self.rgba[b0 - cy0:b1 - cy0, a0 - cx0:a1 - cx0]
        return out


def as_crop(L):
    """A Crop of a layer (a Crop as is; a full-frame array cut to its alpha bbox)."""
    if isinstance(L, Crop):
        return L
    H, W = L.shape[:2]
    ys, xs = np.nonzero(L[..., 3])
    if not len(xs):
        return Crop(0, 0, np.zeros((1, 1, 4), np.uint8), (W, H))
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
    return Crop(x0, y0, L[y0:y1, x0:x1].copy(), (W, H))


def _rows(L, y0, y1, W):
    """Rows y0..y1 of a layer (full array or Crop) as a (y1-y0, W, 4) uint8 array, or None if it has none there."""
    if isinstance(L, Crop):
        h, w = L.rgba.shape[:2]
        a, b = max(y0, L.y0), min(y1, L.y0 + h)
        if a >= b:
            return None
        out = np.zeros((y1 - y0, W, 4), np.uint8)
        out[a - y0:b - y0, L.x0:L.x0 + w] = L.rgba[a - L.y0:b - L.y0]
        return out
    return L[y0:y1]


def _shape(layers, canvas):
    for L in layers:
        if isinstance(L, Crop):
            return L.frame[1], L.frame[0]
        return L.shape[0], L.shape[1]
    c = np.asarray(canvas)
    return c.shape[0], c.shape[1]


def split_labels(base, labels, names, bg, halo_dist=16, ink_drop=30, crop=False, max_band_frac=0.10,
                 max_band_px=MAX_BAND_PX, max_parts=MAX_PARTS):
    """Cut a hard label map into soft-edged layers that recomposite to base.

    base: (H, W, 3) uint8. labels: (H, W) int, -1 = background, else an index into names (names in z order, back to
    front). bg: the flat background colour (3 ints). ink_drop: how much darker than a part's fill counts as its
    ink (outline), the second upper-colour candidate at an edge. Returns ({name: layer}, stats): a layer is a full-frame
    RGBA uint8 array, or with crop=True a Crop (what a master-size cut should use).

    halo_dist: how far (px) off-background pixels still count as a part's soft edge. Set it from the measured edge
    width of the figure being cut (a blurred edge is wider than 16 px); it is carried in the stats.
    max_band_frac: fail fast (CutError) when the soft-edge band is more than this share of the figure's pixels; a
    noisy or random label map would otherwise run for a very long time. max_band_px: the same, as an absolute cap
    (default 3,000,000), so a frame-filling backdrop part cannot hide a huge band behind a small share.
    max_parts: more parts than this gives a CutWarning (the cut still runs; it just takes longer).

    Memory: colour fields are made one part at a time, float32, over the part's band pixels' bbox grown by GROW,
    and only their values at those band pixels are kept; so the peak is O(frame int maps + band + the largest such
    crop), not O(parts x frame)."""
    H, W = labels.shape
    bgc = np.array(bg, np.float64)
    if len(names) > max_parts:
        warnings.warn(CutWarning('%d parts is over max_parts %d: the split will be slow (time grows with the part '
                                 'count)' % (len(names), max_parts)), stacklevel=2)
    Z = labels.astype(np.int32, copy=False)          # z rank = index in names; -1 = bg
    if Z.min() < -1 or Z.max() >= len(names):
        raise CutError('labels must be -1 or an index into names')
    pad = np.pad(Z, 1, constant_values=-1)
    zmax, zmin, lower = Z.copy(), Z.copy(), np.full((H, W), -2, np.int32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            nb = pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
            np.maximum(zmax, nb, out=zmax)
            # outside the frame counts as nothing for zmin (as the old padn = 1e6)
            nbn = nb.copy()
            if dy == -1:
                nbn[0, :] = 10 ** 6
            if dy == 1:
                nbn[-1, :] = 10 ** 6
            if dx == -1:
                nbn[:, 0] = 10 ** 6
            if dx == 1:
                nbn[:, -1] = 10 ** 6
            np.minimum(zmin, nbn, out=zmin)
            del nbn
            np.maximum(lower, np.where(nb < Z, nb, -2), out=lower)
    del pad
    band = zmax != zmin
    del zmin
    U = np.where(Z < zmax, zmax, Z)
    D = np.where(Z < zmax, Z, lower)
    del zmax, lower
    D[band & (D == -2)] = -1
    figure = Z >= 0
    off_bg = (~figure) & (np.abs(base.astype(np.int16) - np.asarray(bg, np.int16)).max(2) > 1) & ~band
    stats = {}
    if off_bg.any() and figure.any():
        # background pixels off the flat colour that touch no part: soft edge of the nearest part (worked in the
        # crop around them, so the distance map is not frame-sized)
        oy, ox = np.nonzero(off_bg)
        g = halo_dist + 2
        y0, y1 = max(int(oy.min()) - g, 0), min(int(oy.max()) + 1 + g, H)
        x0, x1 = max(int(ox.min()) - g, 0), min(int(ox.max()) + 1 + g, W)
        fig_c = figure[y0:y1, x0:x1]
        if fig_c.any():
            dist, (iy, ix) = ndimage.distance_transform_edt(~fig_c, return_indices=True)
            near = Z[y0:y1, x0:x1][iy, ix]
            ob = off_bg[y0:y1, x0:x1]
            ring = ob & (dist <= halo_dist)
            band[y0:y1, x0:x1] |= ring
            U[y0:y1, x0:x1][ring] = near[ring]
            D[y0:y1, x0:x1][ring] = -1
            stats['far_off_bg_px'] = int((ob & (dist > halo_dist)).sum()) + int(off_bg.sum() - ob.sum())
            del dist, iy, ix, near, ring
        else:
            stats['far_off_bg_px'] = int(off_bg.sum())
    else:
        stats['far_off_bg_px'] = int(off_bg.sum())
    del off_bg
    band &= U >= 0
    fig_px = int(figure.sum())
    band_px = int(band.sum())
    band_guard(band_px, fig_px, max_band_frac, max_band_px)
    ys, xs = np.nonzero(band)
    u, d = U[ys, xs], D[ys, xs]
    del U, D
    interior = figure & ~band
    del figure, band
    p = base[ys, xs].astype(np.float64)
    n = len(ys)
    cd = np.zeros((n, 3))
    fest = np.zeros((n, 3))
    fink = np.zeros((n, 3))
    lw = np.array([0.299, 0.587, 0.114], np.float32)
    objs = ndimage.find_objects(Z + 1, max_label=len(names))
    peak_crop = 0
    for i in range(len(names)):
        mu, md = u == i, d == i
        need = mu | md
        if not need.any():
            continue
        ny, nx = ys[need], xs[need]
        y0, y1 = max(int(ny.min()) - GROW, 0), min(int(ny.max()) + 1 + GROW, H)
        x0, x1 = max(int(nx.min()) - GROW, 0), min(int(nx.max()) + 1 + GROW, W)
        peak_crop = max(peak_crop, (y1 - y0) * (x1 - x0))
        sub = base[y0:y1, x0:x1].astype(np.float32)
        mz = Z[y0:y1, x0:x1] == i
        mi = interior[y0:y1, x0:x1] & mz
        if not mi.any():
            fest[mu], fink[mu], cd[md] = p[mu], p[mu], p[md]
            continue
        fb = None
        if objs[i] is not None:
            sl = objs[i]
            whole = interior[sl] & (Z[sl] == i)
            fb = base[sl][whole].astype(np.float64).mean(0)
            del whole
        field = colour_field(sub, mi, fallback=fb)
        dark = mz & ((sub @ lw) < (field @ lw) - ink_drop)
        line = colour_field(sub, dark, fallback=fb) if dark.sum() >= 4 else None
        fy, fx = ys - y0, xs - x0
        fest[mu] = field[fy[mu], fx[mu]]
        fink[mu] = (line if line is not None else field)[fy[mu], fx[mu]]
        cd[md] = field[fy[md], fx[md]]
        del sub, mz, mi, field, dark, line, fy, fx
    cd[d == -1] = bgc
    cd = np.clip(np.round(cd), 0, 255)
    fest = pick_upper(p, cd, [fest, fink])
    del fink
    a8, f8, lt = solve_alpha(p, cd, fest, lower_takes=(d >= 0))
    del fest
    layers = {}
    for i, nm in enumerate(names):
        mu = (u == i) & ~lt & (a8 > 0)
        md = d == i
        boxes = []
        if objs[i] is not None:
            sl = objs[i]
            boxes.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop))
        sel = mu | md
        if sel.any():
            boxes.append((int(ys[sel].min()), int(ys[sel].max()) + 1, int(xs[sel].min()), int(xs[sel].max()) + 1))
        if not boxes:
            L = np.zeros((1, 1, 4), np.uint8)
            layers[nm] = Crop(0, 0, L, (W, H))
            continue
        y0, y1 = min(b[0] for b in boxes), max(b[1] for b in boxes)
        x0, x1 = min(b[2] for b in boxes), max(b[3] for b in boxes)
        L = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        m = interior[y0:y1, x0:x1] & (Z[y0:y1, x0:x1] == i)
        L[m, :3] = base[y0:y1, x0:x1][m]
        L[m, 3] = 255
        del m
        ly, lx = ys - y0, xs - x0
        L[ly[mu], lx[mu], :3] = f8[mu]
        L[ly[mu], lx[mu], 3] = a8[mu]
        keep = md & ~lt
        L[ly[keep], lx[keep], :3] = cd[keep].astype(np.uint8)
        L[ly[keep], lx[keep], 3] = 255
        took = md & lt
        L[ly[took], lx[took], :3] = base[ys[took], xs[took]]
        L[ly[took], lx[took], 3] = 255
        _zero_clear(L)
        layers[nm] = Crop(x0, y0, L, (W, H))
    stats.update(band_px=int(n), figure_px=fig_px, halo_dist=halo_dist, max_band_frac=max_band_frac,
                 max_band_px=max_band_px, parts=len(names), max_parts=max_parts,
                 lower_takes_px=int(lt.sum()),
                 soft_px=int(((a8 > 0) & (a8 < 255) & ~lt).sum()), largest_field_crop_px=int(peak_crop))
    if not crop:
        layers = {k: v.full() for k, v in layers.items()}
    return layers, stats


def unmix_over_known(dressed, under, mask, grow=2, max_band_frac=0.5, max_band_px=MAX_BAND_PX):
    """Alpha of one layer (a garment) over a known under-picture (the nude base). dressed, under: (H, W, 3) uint8;
    mask: (H, W) bool, the garment's hard label (where it is the top). Returns (RGBA uint8 full frame, stats); the
    layer over `under` reproduces `dressed`. Inside the mask the alpha is at least 1/255 even where the garment's
    colour equals the base's, so a garment's own rim never solves to holes.

    The same band guard as split_labels, measured against the mask's pixels. Its share default is 0.5, not 0.10: a
    thin garment's band is a large share of it (a 17 px strap has up to 3 band px on each side, about 35%), while a
    noisy mask's band is several times its own size."""
    P = dressed.astype(np.float64)
    B = under.astype(np.float64)
    st = ndimage.generate_binary_structure(2, 2)
    inner = ndimage.binary_erosion(mask, st, iterations=1)
    near = ndimage.binary_dilation(mask, st, iterations=grow)
    differs = np.abs(P - B).max(2) > TOL
    band = (near & ~inner) & (differs | mask)
    band_guard(int(band.sum()), int(mask.sum()), max_band_frac, max_band_px, what='garment mask', source='garment mask')
    out = np.zeros(dressed.shape[:2] + (4,), np.uint8)
    core = inner & ~band
    out[core, :3] = dressed[core]
    out[core, 3] = 255
    field = colour_field(P, inner if inner.any() else mask)
    ys, xs = np.nonzero(band)
    a_min = mask[ys, xs].astype(np.uint8)
    a8, f8, _ = solve_alpha(P[ys, xs], B[ys, xs], field[ys, xs].astype(np.float64), a_min=a_min)
    out[ys, xs, :3] = f8
    out[ys, xs, 3] = a8
    _zero_clear(out)
    unexplained = differs & ~near
    return out, dict(band_px=int(band.sum()), core_px=int(core.sum()), unexplained_px=int(unexplained.sum()))


def _composite_strips(layers, canvas, ref=None):
    """Float (rounded once) and GPU (rounded per step) composites, strip by strip. Yields (y0, y1, comp, gpu)."""
    H, W = _shape(layers, canvas)
    can = np.asarray(canvas)
    for y0 in range(0, H, STRIP):
        y1 = min(y0 + STRIP, H)
        if can.ndim == 3:
            base = can[y0:y1].astype(np.float64)
        else:
            base = np.broadcast_to(can.astype(np.float64), (y1 - y0, W, 3))
        comp = base.copy()
        gpu = np.round(base)
        for L in layers:
            r = _rows(L, y0, y1, W)
            if r is None:
                continue
            a = r[..., 3:4].astype(np.float64) / 255.0
            rgb = r[..., :3].astype(np.float64)
            comp = comp * (1 - a) + rgb * a
            gpu = np.round(rgb * a + gpu * (1 - a))
        yield y0, y1, np.round(comp).astype(np.int32), gpu.astype(np.int32)


def recomposite(layers, canvas):
    """layers: list of RGBA uint8 full frame or Crop, back to front; canvas: (3,) bg colour or (H, W, 3)
    under-picture. Returns (float composite rounded once, GPU composite rounded per step), both int32 (H, W, 3)."""
    H, W = _shape(layers, canvas)
    c = np.zeros((H, W, 3), np.int32)
    g = np.zeros((H, W, 3), np.int32)
    for y0, y1, comp, gpu in _composite_strips(layers, canvas):
        c[y0:y1], g[y0:y1] = comp, gpu
    return c, g


def gate(layers, canvas, ref, max_level=1):
    """The recomposite gate (fails closed): both composites within max_level of ref per channel, 0 px off by 2+.
    Works strip by strip, so a master-size gate needs no frame-sized float arrays."""
    acc = {k: dict(max_abs_diff=0, px_off_by_1=0, px_off_by_2_or_more=0) for k in ('float', 'gpu')}
    for y0, y1, comp, gpu in _composite_strips(layers, canvas):
        r = np.asarray(ref[y0:y1]).astype(np.int32)
        for k, c in (('float', comp), ('gpu', gpu)):
            dm = np.abs(c - r).max(2)
            a = acc[k]
            a['max_abs_diff'] = max(a['max_abs_diff'], int(dm.max()))
            a['px_off_by_1'] += int((dm == 1).sum())
            a['px_off_by_2_or_more'] += int((dm >= 2).sum())
    ok = True
    for k in acc:
        acc[k]['ok'] = acc[k]['max_abs_diff'] <= max_level and acc[k]['px_off_by_2_or_more'] == 0
        ok &= acc[k]['ok']
    acc['ok'] = bool(ok)
    return acc


def cover_above(layers, i, box=None):
    """Alpha coverage (0..1 float) of layers[i+1:] composited (straight alpha, back to front). Layers are full
    arrays or Crops; box = (x0, y0, x1, y1) limits the work to that part of the frame (default: the whole frame)."""
    if box is None:
        H, W = _shape(layers, None)
        box = (0, 0, W, H)
    x0, y0, x1, y1 = box
    cov = np.zeros((y1 - y0, x1 - x0), np.float32)
    for L in layers[i + 1:]:
        if isinstance(L, Crop):
            cx0, cy0, cx1, cy1 = L.box()
            a0, b0, a1, b1 = max(x0, cx0), max(y0, cy0), min(x1, cx1), min(y1, cy1)
            if a0 >= a1 or b0 >= b1:
                continue                          # does not touch the box
            a = L.rgba[b0 - cy0:b1 - cy0, a0 - cx0:a1 - cx0, 3].astype(np.float32) / np.float32(255.0)
            sub = cov[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
            cov[b0 - y0:b1 - y0, a0 - x0:a1 - x0] = a + sub * (1 - a)
        else:
            a = L[y0:y1, x0:x1, 3].astype(np.float32) / np.float32(255.0)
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


def merge_hidden_crop(cut, paint, above):
    """merge_hidden on Crops: cut is a Crop (a full-frame cut is refused, so a frame-sized layer never slips into
    the crop path), paint a Crop or a full array, above the layers over this one at rest. Works only over the union
    of the cut's and the paint's boxes, so memory is O(that box). Returns (Crop, stats)."""
    if not isinstance(cut, Crop):
        raise TypeError('merge_hidden_crop needs the cut as a Crop (split_labels(..., crop=True))')
    paint = as_crop(paint)
    a, b = cut.box(), paint.box()
    box = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
    cov = cover_above(list(above), -1, box)
    merged, st = merge_hidden(cut.region(*box), paint.region(*box), cov)
    return Crop(box[0], box[1], merged, cut.frame), st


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


def crop_box(alpha, cell, frame, pad=1, origin=(0, 0)):
    """frameRect [x, y, w, h] around alpha > 0 grown by pad, w and h rounded up to a multiple of cell, kept inside
    frame (W, H) by moving the origin, so a mesh of whole cells fits it. origin: where alpha[0, 0] sits in the frame
    (for a Crop's alpha)."""
    ys, xs = np.nonzero(alpha > 0)
    W, H = frame
    x0, y0 = int(xs.min()) + origin[0] - pad, int(ys.min()) + origin[1] - pad
    x1, y1 = int(xs.max()) + 1 + origin[0] + pad, int(ys.max()) + 1 + origin[1] + pad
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
    s.add_argument('--halo-dist', type=float, default=16, help='set it from the measured edge width of the figure')
    s.add_argument('--max-band-frac', type=float, default=0.10)
    s.add_argument('--max-band-px', type=int, default=MAX_BAND_PX)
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
        bad = [n for n in names if not isinstance(n, str) or not re.match(NAME_RE, n)]
        if bad or len(set(names)) != len(names):
            print(json.dumps(dict(error='part names must match %s and be unique' % NAME_RE, bad=bad[:10])))
            return 2
        bg = [int(x) for x in o.bg.split(',')]
        try:
            layers, st = split_labels(base, labels, names, bg, crop=True, halo_dist=o.halo_dist,
                                      max_band_frac=o.max_band_frac, max_band_px=o.max_band_px)
        except CutError as e:
            print(json.dumps(dict(error=str(e))))
            return 1
        out_root = os.path.realpath(o.out)
        for n in names:
            dst = os.path.realpath(os.path.join(out_root, n + '.png'))
            if os.path.dirname(dst) != out_root:
                raise CutError('refusing to write outside --out: %s' % dst)
            _save_rgba(dst, layers[n].full())
        res = dict(stats=st, gate=gate([layers[n] for n in names], bg, base))
        print(json.dumps(res))
        return 0 if res['gate']['ok'] else 1
    if o.cmd == 'unmix':
        from PIL import Image
        with Image.open(o.mask) as im:
            mask = np.asarray(im.convert('L')) > 0
        dressed, under = _load_rgb(o.dressed), _load_rgb(o.under)
        try:
            L, st = unmix_over_known(dressed, under, mask)
        except CutError as e:
            print(json.dumps(dict(error=str(e))))
            return 1
        _save_rgba(o.out, L)
        res = dict(stats=st, gate=gate([L], under, dressed))
        print(json.dumps(res))
        return 0 if res['gate']['ok'] else 1
    if bool(o.bg) == bool(o.under):
        ap.error('gate needs exactly one of --bg and --under')
    ref = _load_rgb(o.ref)
    canvas = _load_rgb(o.under) if o.under else [int(x) for x in o.bg.split(',')]
    res = gate([_load_rgba(p) for p in o.layers], canvas, ref)
    print(json.dumps(res))
    return 0 if res['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
