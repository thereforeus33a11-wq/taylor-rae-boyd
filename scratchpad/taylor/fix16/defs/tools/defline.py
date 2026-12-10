#!/usr/bin/env python3
"""defline.py - render definition lines and soft form shading onto a v14 base.

Usage:
  python defline.py --base BASE.png --strokes STROKES.json --out PREFIX
                    [--protect MASK.png ...] [--no-auto-protect]
                    [--view front] [--kind bare] [--ss 4] [--filter box|lanczos]
                    [--protect-fade 6] [--quiet]

Writes (PREFIX may include a directory; it is created):
  PREFIX_layer.png      RGBA definition layer (8-bit, straight alpha), transparent
                        everywhere else. PIL Image.alpha_composite(base, layer)
                        reproduces PREFIX_composite.png byte for byte, so it can be
                        composited on top of v14 + v16face + v16chest in v15
                        (deflib.composite_layer / apply_layer.py).
  PREFIX_ink.png        RGBA of the line items only (ink colour, coverage alpha),
                        for gate.py's colour and width checks.
  PREFIX_shade_mul.png  RGB multiply layer of the shade items only (255 = no
                        change), for editors that use a multiply layer.
  PREFIX_change.png     change mask (white = layer alpha > 0). Every pixel outside
                        it is byte-identical to the base.
  PREFIX_composite.png  base with the layer applied.
  PREFIX_report.json    per item: bbox, pixels, clipped fraction, warnings.

Strokes JSON: a list of items, or {"view": "front_bare", "defaults": {...},
"items": [...]}. Coordinates are base pixels (pixel centres at integers).

  line item:
    {"type": "line", "name": "hipV_L",
     "curve": "polyline" | "spline" (Catmull-Rom through the points) |
              "bezier" (cubic: P0 C1 C2 P1 C1 C2 P2 ...),
     "points": [[x, y], ...],
     "width": 2.0 | [start, peak, end] | {"start": .15, "peak": 2.0, "end": .15,
               "taper_in": px, "taper_out": px, "shape": "pow"|"cos"|"linear"|"sqrt",
               "power": 0.65, "peak_at": 0.5}
       or "widths": [w0, w1, ..., wn]  (equal arc-length steps)
       Default: start/end 0.15, peak 2.0, tapers = the view's measured taper
       length (style.json defaults.<view_kind>.taper_px, pow 0.65), capped at
       half the line length. [start, peak, end] uses the same default tapers.
     "color": [r, g, b]   default: the view's measured v14 ink (style.json)
     "opacity": 1.0,
     "opacities": [o0, ..., on]  optional, equal arc-length steps (PCHIP), multiplies
              "opacity" along the line (per pixel, by the nearest centreline point):
              fade a line's weight in or out at a constant width (added fix round 2,
              front defs job),
     "colors": [[r, g, b], ...]  optional, equal arc-length steps (linear), replaces
              "color" along the line: a colour cross-fade within one stroke, e.g. a
              brown tip grading into dark ink (added fix round 2, front defs job),
     "blend": "ink" (normal, darken-guarded: never lightens a channel, so a line
              running into the black outline leaves it as it is) | "multiply",
     "clip": "skin" (default: inside the outline, never on hair, clothes,
             background, the rim band or the outline; DECISIONS P6 clips the
             merged layer to the skin mask anyway) | "body" (skin + the outline
             and rim next to skin, for a line that must tuck into the outline;
             the darken guard leaves the black outline as it is) | "tan" |
             "pale" | "none" | "path/to/mask.png"}

  shade item (soft multiply form shading):
    {"type": "shade", "name": "glute_L",
     "polygon": [[x, y], ...]            filled polygon, or
     "points": [...], "curve": ..., "width": 40   a soft wide stroke, or
     "map": "coverage.png"   a grayscale coverage map the size of the base
                          (8-bit 0-255 or 16-bit 0-65535 = coverage 0..1), for a
                          computed smooth field; feather defaults to 0 for maps,
     "color": [r, g, b]   multiply colour (default: the view's measured local
                          shade colour for tan skin, style.json shade_tan),
     "strength": 0.25,    0..1 (1 = the full multiply colour)
     "feather": 12,       Gaussian feather radius px (sigma = feather / 2)
     "clip": "skin" (default for shades; use it so a shadow crosses a tan line
             continuously, DECISIONS C/H3: a multiply keeps the tan step and
             only darkens) | "tan" | "pale" | "body" | "none" | mask}

Protect masks: pixels inside any protect mask are never changed (the layer is
clipped there). By default the view's head/neck mask and, on the front, the
chest mask (fix16/chest/mask_v16chest.png, else the measured box) are added
(--no-auto-protect turns that off). Shade items fade to zero over
--protect-fade px before a protect boundary so no hard seam is cut there.

Rendering: every line is the union of discs of radius w(s)/2 along a dense
centreline (0.05 px steps), evaluated at ss x ss sub-pixels per base pixel
with a one-sub-pixel linear edge ramp, then box-averaged (or Lanczos) to base
pixels. Polygons are filled at ss x with 1/16 sub-pixel precision and averaged.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deflib as dl  # noqa: E402


def load_strokes(path):
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        return dict(items=data)
    if 'items' not in data:
        raise ValueError('strokes JSON needs a list of items or {"items": [...]}')
    return data


def view_defaults(view, kind, style, override):
    d = dict(ink=[20.0, 5.4, 3.5], taper_px=24.0, taper_shape='pow', taper_power=0.65, peak_w=2.0,
             shade_tan=[204, 177, 162], shade_pale=[216, 204, 195], start_w=0.15, end_w=0.15)
    if style:
        ref = style.get('reference', {})
        if ref.get('ink_rgb'):
            d['ink'] = ref['ink_rgb']
        vd = style.get('defaults', {}).get(f'{view}_{kind}') or style.get('defaults', {}).get(f'{view}_bare')
        if vd:
            d['ink'] = vd.get('ink_rgb', d['ink'])
            d['taper_px'] = vd.get('taper_px', d['taper_px'])
            d['taper_power'] = vd.get('taper_power', d['taper_power'])
            if vd.get('shade_tan'):
                d['shade_tan'] = vd['shade_tan']
            if vd.get('shade_pale'):
                d['shade_pale'] = vd['shade_pale']
    for k, v in (override or {}).items():
        d[k] = v
    return d


def item_width(item, s, D):
    total = float(s[-1]) if len(s) else 0.0
    if 'widths' in item:
        return dl.width_profile(item, s)
    W = item.get('width')
    tp = min(float(D['taper_px']), total / 2.0)
    base = dict(start=D['start_w'], peak=D['peak_w'], end=D['end_w'], taper_in=tp, taper_out=tp,
                shape=D['taper_shape'], power=D['taper_power'])
    if W is None:
        spec = base
    elif np.isscalar(W):
        return np.full_like(s, float(W))
    elif isinstance(W, (list, tuple)):
        spec = dict(base, start=W[0], peak=W[1], end=W[2] if len(W) > 2 else W[0])
    else:
        spec = dict(base)
        spec.update(W)
        if 'peak_at' in W and 'taper_in' not in W and 'taper_out' not in W:
            spec.pop('taper_in')
            spec.pop('taper_out')
        if 'taper_in' in spec:
            spec['taper_in'] = min(float(spec['taper_in']), total)
            spec['taper_out'] = min(float(spec['taper_out']), total)
    return dl.width_profile(dict(width=spec), s)


def _arc_param(C, s, x0, y0, x1, y1):
    """Arc-length fraction (0..1) of the nearest dense centreline point for every pixel centre
    of the box x0..x1, y0..y1 (inclusive). Used by the optional per-line "opacities"/"colors"."""
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    _, j = cKDTree(C).query(np.c_[xx.ravel(), yy.ravel()].astype(np.float64))
    tot = float(s[-1]) if len(s) and s[-1] > 0 else 1.0
    return (np.asarray(s)[j] / tot).reshape(xx.shape)


def _along(vals, u):
    """Values at equal arc-length steps -> per-pixel values at fractions u (PCHIP)."""
    v = np.asarray(vals, float)
    if v.size == 1:
        return np.full(u.shape, float(v[0]))
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(np.linspace(0, 1, v.size), v)(np.clip(u, 0, 1))


def _along_rgb(cols, u):
    """Colours at equal arc-length steps -> per-pixel RGB (h, w, 3), linear per channel."""
    c = np.asarray(cols, float).reshape(-1, 3)
    if len(c) == 1:
        return np.broadcast_to(c[0], u.shape + (3,)).astype(np.float64)
    x = np.linspace(0, 1, len(c))
    uu = np.clip(u, 0, 1)
    return np.stack([np.interp(uu, x, c[:, k]) for k in range(3)], -1)


def load_cov_map(path, shape):
    """Coverage map for a shade item ("map"): 8-bit or 16-bit grayscale PNG -> float 0..1."""
    im = Image.open(path)
    a = np.array(im)
    if a.ndim == 3:
        a = a[..., 0]
    scale = 65535.0 if (im.mode.startswith('I') or a.dtype == np.uint16 or a.max() > 255) else 255.0
    a = np.clip(a.astype(np.float32) / scale, 0, 1)
    if a.shape != tuple(shape[:2]):
        raise ValueError(f'map {path} is {a.shape}, image is {shape[:2]}')
    return a


def clip_mask(spec, fm, shape, cache):
    if spec in (None, 'none', False):
        return None
    if spec in ('skin', 'body', 'tan'):
        return fm[spec]
    if spec == 'pale':
        return fm['skin'] & ~fm['tan']
    if spec not in cache:
        cache[spec] = dl.load_mask(spec, shape)
    return cache[spec]


def render(base, data, protect=None, view=None, kind=None, ss=4, filt='box', protect_fade=6.0,
           fm=None, quiet=False):
    """Returns dict(layer=RGBA uint8, ink=RGBA uint8, shade_mul=RGB uint8,
    composite=RGB uint8, change=bool, report=list)."""
    H, W = base.shape[:2]
    style = dl.load_style()
    view = view or data.get('view_name') or (data.get('view', '').split('_')[0] if data.get('view') else None)
    if kind is None and data.get('view') and '_' in data['view']:
        kind = data['view'].split('_')[1]
    D = view_defaults(view, kind or 'bare', style, data.get('defaults'))
    if fm is None:
        fm = dl.figure_masks(base)
    prot = np.zeros((H, W), bool) if protect is None else protect.astype(bool)
    keep_prot = (~prot).astype(np.float32)
    if protect_fade > 0 and prot.any():
        dist = ndi.distance_transform_edt(~prot)
        fade = np.clip(dist / protect_fade, 0, 1).astype(np.float32)
        fade[prot] = 0
    else:
        fade = keep_prot
    O = base.astype(np.float64).copy()
    Lc = np.zeros((H, W, 3), np.float64)
    La = np.zeros((H, W), np.float64)
    Ic = np.zeros((H, W, 3), np.float64)
    Ia = np.zeros((H, W), np.float64)
    Mul = np.ones((H, W, 3), np.float64)
    cache = {}
    report = []
    for n, it in enumerate(data['items']):
        typ = it.get('type', 'line')
        name = it.get('name', f'{typ}_{n}')
        rep = dict(name=name, type=typ, warnings=[])
        if typ == 'line':
            C, s = dl.curve_points(it)
            w = item_width(it, s, D)
            cov, bb = dl.stroke_coverage(C, w, (H, W), ss=ss, filt=filt)
            opacity = float(it.get('opacity', 1.0))
            blend = it.get('blend', 'ink')
            col = np.array(it.get('color', D['ink']), float)
            clip = clip_mask(it.get('clip', 'skin'), fm, (H, W), cache)
            pfade = keep_prot
            rep.update(length=round(float(s[-1]), 1), peak_w=round(float(w.max()), 2))
        elif typ == 'shade':
            if 'map' in it:
                cov = load_cov_map(it['map'], (H, W))
            elif 'polygon' in it:
                cov = dl.polygon_coverage(it['polygon'], (H, W), ss=ss, filt=filt)
            else:
                C, s = dl.curve_points(it)
                w = item_width(dict(it, width=it.get('width', 30.0)), s, D) if 'widths' not in it else dl.width_profile(it, s)
                cov, _ = dl.stroke_coverage(C, w, (H, W), ss=ss, filt=filt)
            cov = dl.feather(cov, float(it.get('feather', 0.0 if 'map' in it else 10.0)))
            opacity = float(it.get('strength', 0.25))
            blend = 'multiply'
            cspec = it.get('clip', 'skin')
            default_col = D['shade_pale'] if cspec == 'pale' else D['shade_tan']
            col = np.array(it.get('color', default_col), float)
            clip = clip_mask(cspec, fm, (H, W), cache)
            pfade = fade
            ys, xs = np.nonzero(cov > 1e-4)
            bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
        else:
            raise ValueError(f'item {name}: unknown type {typ}')
        if bb is None:
            rep['warnings'].append('empty item (nothing rendered)')
            report.append(rep)
            continue
        x0, y0, x1, y1 = [int(v) for v in bb]
        sl = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        a_raw = cov[sl].astype(np.float64) * opacity
        if typ == 'line' and ('opacities' in it or 'colors' in it):
            # optional per-arc-length opacity / colour (fix round 2 addition; absent = unchanged)
            u_px = _arc_param(C, s, x0, y0, x1, y1)
            if 'opacities' in it:
                a_raw *= np.clip(_along(it['opacities'], u_px), 0.0, 1.0)
            if 'colors' in it:
                col = _along_rgb(it['colors'], u_px)
        a = a_raw.copy()
        if clip is not None:
            a *= clip[sl]
        a *= pfade[sl]
        tot = a_raw.sum()
        lost = 1 - a.sum() / tot if tot > 0 else 0.0
        rep['clipped_fraction'] = round(float(lost), 3)
        if prot[sl].any() and (a_raw * prot[sl]).sum() > 0.01 * tot:
            rep['warnings'].append(f'{(a_raw * prot[sl]).sum() / tot:.1%} of the item fell in a protect mask (removed)')
        if lost > 0.05:
            rep['warnings'].append(f'{lost:.1%} of the item clipped (clip mask / protect)')
        Ob = O[sl]
        if blend == 'multiply':
            Cc = Ob * (col / 255.0)
            Mul[sl] *= 1 - a[..., None] * (1 - col / 255.0)
        else:
            colb = col if np.ndim(col) == 3 else col[None, None, :]
            Cc = np.minimum(Ob, colb) if it.get('guard', True) else np.broadcast_to(colb, Ob.shape)
            if typ == 'line':
                ai = a
                IA = ai + Ia[sl] * (1 - ai)
                Ic[sl] = (col * ai[..., None] + Ic[sl] * (Ia[sl] * (1 - ai))[..., None]) / np.maximum(IA, 1e-12)[..., None]
                Ia[sl] = IA
        O[sl] = Ob * (1 - a[..., None]) + Cc * a[..., None]
        A_new = a + La[sl] * (1 - a)
        Lc[sl] = (Cc * a[..., None] + Lc[sl] * (La[sl] * (1 - a))[..., None]) / np.maximum(A_new, 1e-12)[..., None]
        La[sl] = A_new
        if typ == 'line':
            outside = (a > 0.05) & ~fm['skin'][sl]
            if outside.sum():
                rep['ink_px_outside_skin'] = int(outside.sum())
        rep['bbox'] = [x0, y0, x1, y1]
        rep['pixels'] = int((a > 0.5 / 255).sum())
        rep['max_alpha'] = round(float(a.max()), 3)
        report.append(rep)
    # quantise the layer, composite
    A8 = np.rint(np.clip(La, 0, 1) * 255).astype(np.uint8)
    layer = np.zeros((H, W, 4), np.uint8)
    on = A8 > 0
    layer[..., :3][on] = np.clip(np.rint(Lc[on]), 0, 255).astype(np.uint8)
    layer[..., 3] = A8
    layer[prot] = 0
    comp = dl.composite_layer(base, layer)
    I8 = np.rint(np.clip(Ia, 0, 1) * 255).astype(np.uint8)
    ink = np.zeros((H, W, 4), np.uint8)
    ion = I8 > 0
    ink[..., :3][ion] = np.clip(np.rint(Ic[ion]), 0, 255).astype(np.uint8)
    ink[..., 3] = I8
    ink[prot] = 0
    mul = np.clip(np.rint(Mul * 255), 0, 255).astype(np.uint8)
    change = layer[..., 3] > 0
    ferr = float(np.abs(comp.astype(float) - O).max()) if change.any() else 0.0
    return dict(layer=layer, ink=ink, shade_mul=mul, composite=comp, change=change, report=report,
                float_vs_8bit_max=ferr, defaults=D)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', required=True)
    ap.add_argument('--strokes', required=True)
    ap.add_argument('--out', required=True, help='output prefix, e.g. work/front_bare_v16defs')
    ap.add_argument('--protect', action='append', default=[], help='protect mask PNG (white = never change); repeatable')
    ap.add_argument('--no-auto-protect', action='store_true')
    ap.add_argument('--view', choices=dl.VIEWS)
    ap.add_argument('--kind', choices=dl.KINDS)
    ap.add_argument('--ss', type=int, default=4)
    ap.add_argument('--filter', default='box', choices=['box', 'lanczos'])
    ap.add_argument('--protect-fade', type=float, default=6.0)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    base = dl.load_rgb(a.base)
    gv, gk = dl.guess_view_kind(a.base)
    view, kind = a.view or gv, a.kind or gk
    data = load_strokes(a.strokes)
    prot = np.zeros(base.shape[:2], bool)
    used = []
    if not a.no_auto_protect and view:
        for k, m in dl.protect_masks(base.shape, view).items():
            prot |= m
            used.append(f'auto:{k}')
    for p in a.protect:
        prot |= dl.load_mask(p, base.shape)
        used.append(p)
    res = render(base, data, prot, view, kind, a.ss, a.filter, a.protect_fade, quiet=a.quiet)
    d = os.path.dirname(a.out)
    if d:
        os.makedirs(d, exist_ok=True)
    Image.fromarray(res['layer'], 'RGBA').save(a.out + '_layer.png')
    Image.fromarray(res['ink'], 'RGBA').save(a.out + '_ink.png')
    Image.fromarray(res['shade_mul']).save(a.out + '_shade_mul.png')
    dl.save_mask(a.out + '_change.png', res['change'])
    Image.fromarray(res['composite']).save(a.out + '_composite.png')
    # self-check: outside the change mask byte-identical, protect untouched
    comp = res['composite']
    diff = np.any(comp != base, axis=-1)
    out_bad = int((diff & ~res['change']).sum())
    prot_bad = int((diff & prot).sum())
    rep = dict(base=os.path.abspath(a.base), strokes=os.path.abspath(a.strokes), view=view, kind=kind,
               protect=used, ss=a.ss, filter=a.filter, defaults=res['defaults'],
               changed_px=int(res['change'].sum()), differing_px=int(diff.sum()),
               outside_change_differing=out_bad, protect_differing=prot_bad,
               float_vs_8bit_max=round(res['float_vs_8bit_max'], 3), items=res['report'])
    with open(a.out + '_report.json', 'w') as f:
        json.dump(rep, f, indent=1, default=float)
    if not a.quiet:
        print(f'defline: {len(res["report"])} items, layer px {rep["changed_px"]}, differing px {rep["differing_px"]}, '
              f'outside-mask differing {out_bad}, protect differing {prot_bad}')
        for r in res['report']:
            w = ('  WARN ' + '; '.join(r['warnings'])) if r['warnings'] else ''
            print(f"  {r['type']:5s} {r['name']:24s} bbox {r.get('bbox')} px {r.get('pixels')} "
                  f"clipped {r.get('clipped_fraction')}{w}")
        print('wrote', a.out + '_{layer,ink,shade_mul,change,composite}.png and _report.json')
    if out_bad or prot_bad:
        sys.exit(2)


if __name__ == '__main__':
    main()
