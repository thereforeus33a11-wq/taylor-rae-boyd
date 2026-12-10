#!/usr/bin/env python3
"""gate.py - quality gate for a definition layer (DECISIONS O3, M1c).

Usage:
  python gate.py --base BASE.png --composite PREFIX_composite.png
                 [--layer PREFIX_layer.png] [--ink PREFIX_ink.png]
                 [--change PREFIX_change.png] [--protect MASK.png ...]
                 [--no-auto-protect] [--view front] [--kind bare]
                 [--out PREFIX_gate] [--edge-tol 0.15] [--de-tol 8]
  or simply:
  python gate.py --base BASE.png --prefix PREFIX     (finds PREFIX_composite/_layer/_ink/_change.png)

Checks (all REQUIRED ones must pass for PASS):
  A  outside change mask   composite == base for every pixel outside the change
                           mask (mask = --change, else layer alpha > 0).   == 0 px
  B  protect masks         composite == base inside every protect mask (auto:
                           head/neck, front chest; plus --protect).        == 0 px
  C  layer reproduces      PIL alpha_composite(base, layer) == composite.  == 0 px
  D  no lightening         no pixel lighter than the base by >= 2 luma levels
                           (a definition layer only darkens).              == 0 px
  E  ink stays on the body ink (alpha >= 0.02) on hair, clothes or background
                           (outside the body mask, minus any --allow-ink
                           junction masks).                                == 0 px
     INFO: ink in the outline / rim zone (outside skin but on the body).
  F1 edge width, matched   10-90 % edge width of the NEW lines (median), same
                           code as STYLE.md, compared with v14's own interior
                           lines of the same width class (FWHM bins
                           0-1.4-1.9-2.6-inf px; this base's bins with >= 60
                           profiles, else pooled over the 8 bases).
                           new <= matched v14 + 0.15 px
  F2 edge width, p75       new p75 <= this base's v14 p75 + 0.15 px
     INFO F0: new median vs this base's overall v14 median + 0.15 (unmatched;
              thin-line widths dominate it, so wider crisp strokes can exceed
              it - see STYLE.md).
  G  ink colour            each ink stroke's colour (from the ink layer) within
                           dE76 <= 8 of a measured v14 ink: this view's dark ink
                           or the brown crease ink of the front hip V, plus any
                           measured v14 inks listed for this view in
                           tools/ink_refs_extra.json (e.g. the back's family-B
                           secondary-line brown).
     INFO: composite core colour of the new lines' darkest, fully inked profiles
           vs v14's ink estimate.
     --g-min-alpha A: ink alpha threshold for the strokes check G looks at
           (default 0.5; 0.1 also checks faint, low-opacity strokes). Added in fix
           round 1 by the herleft defs job.
  G2 composite core warmth (opt-in, --core-check; added in fix round 1 by the
           herleft defs job): for every ink stroke component (alpha >= --g-min-alpha)
           the composite core colour (darkest 25 % of its pixels) is compared with
           the local skin (composite ring 3-6 px around it, minus ink, outline and
           rim-coloured pixels). warmth = core/skin ratio R - ratio B, gd = 1 - ratio G.
           It must be within --core-tol (0.03) of the warmth that one of this view's
           measured warm v14 interior inks (tools/ink_refs_extra.json for this view,
           luma > 25; if none, the front crease brown) would give over the same skin
           at the same gd. Catches near-black ink laid
           at low opacity, which composites grey instead of v14's warm brown.
  H  enough samples        >= 10 valid new-line profiles (else F cannot be judged).
                           Skipped when the layer has no ink strokes.

Writes PREFIX_gate.json and crop sheets PREFIX_gate_sheet_NN.png: base | composite
at 3x (nearest neighbour) for every changed region.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deflib as dl  # noqa: E402


def extra_inks(view, kind):
    """Extra measured v14 reference inks for check G from tools/ink_refs_extra.json:
    {"<view>": {label: [r, g, b]}, "<view>_<kind>": {...}}. Keys starting with '_' are notes."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ink_refs_extra.json')
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        d = json.load(f)
    out = {}
    for key in (str(view), f'{view}_{kind}'):
        for k, v in (d.get(key) or {}).items():
            if not str(k).startswith('_'):
                out[k] = v
    return out


def regions(change, pad=12, merge=10, tile=220, H=None, W=None):
    if not change.any():
        return []
    m = cv2.dilate(change.astype(np.uint8), np.ones((2 * merge + 1,) * 2, np.uint8)) > 0
    lab, n = ndi.label(m)
    boxes = []
    for sl in ndi.find_objects(lab):
        y0, y1 = sl[0].start, sl[0].stop
        x0, x1 = sl[1].start, sl[1].stop
        x0, y0 = max(x0 - pad + merge, 0), max(y0 - pad + merge, 0)
        x1, y1 = min(x1 + pad - merge, W), min(y1 + pad - merge, H)
        # split big boxes into tiles
        for ty in range(y0, y1, tile):
            for tx in range(x0, x1, tile):
                bx1, by1 = min(tx + tile, x1), min(ty + tile, y1)
                if change[ty:by1, tx:bx1].any():
                    boxes.append((tx, ty, bx1, by1))
    return boxes


def core_warmth(base, comp, inkA, lab, n, warm_refs, tol, fm):
    """G2 helper: per stroke component, composite core vs local skin warmth, compared with the warmth the
    view's warm v14 inks give over the same skin at the same darkening (gd = 1 - core_G/skin_G)."""
    if not warm_refs:
        return dict(worst=0.0, note='no warm v14 ink listed for this view in ink_refs_extra.json: skipped', strokes=[])
    b = base.astype(float)
    c = comp.astype(float)
    Lb = dl.luma(b)
    rimlike = ((b[..., 0] - b[..., 2]) < 35) & (b.mean(-1) > 140)
    ok_skin = fm['skin'] & ~rimlike & (Lb > 80) & (inkA < 0.02)
    k_in = np.ones((3, 3), np.uint8)
    out, worst = [], 0.0
    for i in range(1, n + 1):
        sel = lab == i
        if sel.sum() < 6:
            continue
        ys, xs = np.nonzero(sel)
        y0, y1 = max(ys.min() - 8, 0), min(ys.max() + 9, sel.shape[0])
        x0, x1 = max(xs.min() - 8, 0), min(xs.max() + 9, sel.shape[1])
        s = sel[y0:y1, x0:x1].astype(np.uint8)
        ring = (cv2.dilate(s, np.ones((13, 13), np.uint8)) > 0) & ~(cv2.dilate(s, np.ones((7, 7), np.uint8)) > 0)
        ring &= ok_skin[y0:y1, x0:x1]
        if ring.sum() < 10:
            continue
        skin = np.median(c[y0:y1, x0:x1][ring], 0)
        drop = Lb[y0:y1, x0:x1] - dl.luma(c[y0:y1, x0:x1])
        dsel = drop[s > 0]
        thr = np.percentile(dsel, 75)
        core = c[y0:y1, x0:x1][(s > 0) & (drop >= thr)].mean(0)
        r = core / np.maximum(skin, 1)
        gd, warm = 1 - r[1], r[0] - r[2]
        if gd < 0.05:
            continue
        best, bk = 9.0, None
        for k, v in warm_refs.items():
            q = np.asarray(v, float) / np.maximum(skin, 1)
            if 1 - q[1] <= 1e-3:
                continue
            al = min(gd / (1 - q[1]), 1.0)
            pred = al * (q[0] - q[2])
            if abs(warm - pred) < best:
                best, bk = abs(warm - pred), (k, pred)
        if bk is None:
            continue
        worst = max(worst, best)
        out.append(dict(bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], px=int(sel.sum()),
                        core=[round(float(v)) for v in core], skin=[round(float(v)) for v in skin],
                        gd=round(float(gd), 3), warmth=round(float(warm), 3), pred=round(float(bk[1]), 3),
                        dw=round(float(warm - bk[1]), 3), ref=bk[0][:40]))
    out.sort(key=lambda d: -abs(d['dw']))
    return dict(worst=round(float(worst), 3), n=len(out), strokes=out[:40])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', required=True)
    ap.add_argument('--prefix', help='defline output prefix (finds _composite/_layer/_ink/_change.png)')
    ap.add_argument('--composite')
    ap.add_argument('--layer')
    ap.add_argument('--ink')
    ap.add_argument('--change')
    ap.add_argument('--protect', action='append', default=[])
    ap.add_argument('--no-auto-protect', action='store_true')
    ap.add_argument('--view', choices=dl.VIEWS)
    ap.add_argument('--kind', choices=dl.KINDS)
    ap.add_argument('--out', help='output prefix for the json and crop sheets (default PREFIX_gate)')
    ap.add_argument('--edge-tol', type=float, default=0.15)
    ap.add_argument('--de-tol', type=float, default=8.0)
    ap.add_argument('--scale', type=int, default=3)
    ap.add_argument('--allow-ink', action='append', default=[],
                    help='junction mask(s) where check E allows ink outside the body mask: a line that '
                         'tucks into a thin outline the body mask misses (added by the front defs job, '
                         'fix round 1). Keep each mask to the few junction pixels.')
    ap.add_argument('--g-min-alpha', type=float, default=0.5,
                    help='ink alpha threshold for check G strokes (default 0.5; 0.1 includes faint strokes)')
    ap.add_argument('--core-check', action='store_true',
                    help='make G2 (composite core warmth vs the view warm v14 inks) a required check')
    ap.add_argument('--core-tol', type=float, default=0.03)
    a = ap.parse_args()
    if a.prefix:
        for k in ('composite', 'layer', 'ink', 'change'):
            p = f'{a.prefix}_{k}.png'
            if getattr(a, k) is None and os.path.exists(p):
                setattr(a, k, p)
    if not a.composite:
        ap.error('--composite or --prefix needed')
    out = a.out or ((a.prefix + '_gate') if a.prefix else os.path.splitext(a.composite)[0] + '_gate')
    od = os.path.dirname(out)
    if od:
        os.makedirs(od, exist_ok=True)

    base = dl.load_rgb(a.base)
    comp = dl.load_rgb(a.composite)
    H, W = base.shape[:2]
    if comp.shape != base.shape:
        print('FAIL: composite size', comp.shape, '!= base', base.shape)
        sys.exit(1)
    gv, gk = dl.guess_view_kind(a.base)
    view, kind = a.view or gv, a.kind or gk
    layer = np.array(Image.open(a.layer).convert('RGBA')) if a.layer else None
    ink = np.array(Image.open(a.ink).convert('RGBA')) if a.ink else None
    if a.change:
        change = dl.load_mask(a.change, base.shape)
    elif layer is not None:
        change = layer[..., 3] > 0
    else:
        change = None
    prot = {}
    if not a.no_auto_protect and view:
        prot.update(dl.protect_masks(base.shape, view))
    for p in a.protect:
        prot[os.path.basename(p)] = dl.load_mask(p, base.shape)
    style = dl.load_style() or {}
    checks = []

    def add(key, name, ok, value, rule, info=False):
        checks.append(dict(key=key, name=name, ok=bool(ok), value=value, rule=rule, info=info))

    diff = np.any(comp != base, axis=-1)
    # A
    if change is None:
        add('A', 'outside change mask identical', True, 'no change mask or layer given: derived from the diff', 'info', True)
        change = diff
    else:
        n = int((diff & ~change).sum())
        add('A', 'pixels differing outside the change mask', n == 0, n, '== 0')
    # B
    for k, m in prot.items():
        n = int((diff & m).sum())
        add('B', f'pixels differing inside protect "{k}"', n == 0, n, '== 0')
    if not prot:
        add('B', 'protect masks', True, 'none given', 'info', True)
    # C
    if layer is not None:
        rc = dl.composite_layer(base, layer)
        n = int(np.any(rc != comp, axis=-1).sum())
        add('C', 'alpha_composite(base, layer) != composite', n == 0, n, '== 0')
        n_l = int(((layer[..., 3] > 0) & np.any(np.stack([m for m in prot.values()], 0), 0)).sum()) if prot else 0
        add('C', 'layer alpha > 0 inside protect masks', n_l == 0, n_l, '== 0')
    # D
    Lb, Lc_ = dl.luma(base.astype(float)), dl.luma(comp.astype(float))
    n = int(((Lc_ - Lb) >= 2).sum())
    add('D', 'pixels lightened by >= 2 luma levels', n == 0, n, '== 0')
    fm = dl.figure_masks(base)
    inkA = ink[..., 3].astype(float) / 255 if ink is not None else None
    if inkA is None and layer is not None:
        # no ink layer: treat dark layer pixels as ink
        inkA = (layer[..., 3] / 255.0) * (dl.luma(layer[..., :3].astype(float)) < 120)
    if inkA is not None:
        allow = np.zeros(inkA.shape, bool)
        for p in a.allow_ink:
            allow |= dl.load_mask(p, base.shape)
        n = int(((inkA >= 0.02) & ~fm['body'] & ~allow).sum())
        add('E', 'ink pixels on hair / clothes / background (outside body)', n == 0, n, '== 0')
        if a.allow_ink:
            add('E.a', 'ink pixels outside body inside --allow-ink junction masks', True,
                dict(px=int(((inkA >= 0.02) & ~fm['body'] & allow).sum()), mask_px=int(allow.sum())), 'info', True)
        n2 = int(((inkA >= 0.02) & fm['body'] & ~fm['skin']).sum())
        add('E.i', 'ink pixels in the outline / rim zone', True, n2, 'info', True)

    # F: edge widths
    res_new = None
    has_ink = inkA is not None and (inkA >= 0.25).sum() > 0
    if has_ink:
        Lb_f = Lb
        Db = dl.darkness(Lb_f, 9)
        ref_reg = dl.interior_region(fm, prot)
        ref_reg &= ~(cv2.dilate((inkA > 0).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
        ref_reg[2250:] = False
        m_ref, pts_ref, _ = dl.measure_region(base, ref_reg, L=Lb_f, D=Db)
        new_zone = cv2.dilate((inkA >= 0.25).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        Lc_f = Lc_
        Dc = dl.darkness(Lc_f, 9)
        # v14 lines that the layer did not visibly strengthen are not "new";
        # a strengthened old line (composite darker by > 8 levels) is measured
        old_lines = cv2.dilate((Db > 25).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        stronger = cv2.dilate(((Dc - Db) > 8).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        new_reg = new_zone & (~old_lines | stronger) & \
            (cv2.erode(fm['body'].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
        for m in prot.values():
            new_reg &= ~m
        m_new, pts_new, _ = dl.measure_region(comp, new_reg, L=Lc_f, D=Dc, min_len=6)
        inkL = 11.0
        sref = dl.line_stats(m_ref, inkL) if m_ref is not None else dict(n=0)
        snew = dl.line_stats(m_new, inkL) if m_new is not None else dict(n=0)
        nn = snew.get('n', 0)
        add('H', 'valid new-line profiles', nn >= 10, nn, '>= 10')
        if nn >= 10 and sref.get('n', 0) >= 10:
            bins = dl.EDGE_BINS
            ref_b = dl.edge_by_fwhm(m_ref)
            pooled = (style.get('reference') or {}).get('edge_by_fwhm_pooled')
            new_b = dl.edge_by_fwhm(m_new)
            num = den = 0.0
            used = []
            for b in range(len(bins) - 1):
                nb = new_b[b][1]
                if nb == 0:
                    continue
                if ref_b[b][0] is not None and ref_b[b][1] >= 60:
                    rv, src = ref_b[b][0], 'base'
                elif pooled and pooled[b][0] is not None:
                    rv, src = pooled[b][0], 'pooled'
                else:
                    rv, src = sref['edge_w_median'], 'base-all'
                num += rv * nb
                den += nb
                used.append(dict(bin=f'{bins[b]}-{bins[b + 1]}', n_new=nb, new_median=None if new_b[b][0] is None
                                 else round(new_b[b][0], 3), ref=round(rv, 3), ref_src=src))
            matched = num / den
            add('F1', 'edge width median (px): new vs matched v14', snew['edge_w_median'] <= matched + a.edge_tol,
                dict(new=round(snew['edge_w_median'], 3), v14_matched=round(matched, 3), bins=used),
                f'new <= v14_matched + {a.edge_tol}')
            add('F2', 'edge width p75 (px): new vs v14', snew['edge_w_p75'] <= sref['edge_w_p75'] + a.edge_tol,
                dict(new=round(snew['edge_w_p75'], 3), v14=round(sref['edge_w_p75'], 3)),
                f'new <= v14 + {a.edge_tol}')
            add('F0', 'edge width median (px): new vs v14 overall (unmatched)',
                snew['edge_w_median'] <= sref['edge_w_median'] + a.edge_tol,
                dict(new=round(snew['edge_w_median'], 3), v14=round(sref['edge_w_median'], 3),
                     new_fwhm=round(snew['fwhm_median'], 2), v14_fwhm=round(sref['fwhm_median'], 2)),
                f'info: new <= v14 + {a.edge_tol}', True)
            add('F.i', 'new lines FWHM / coverage width median (px)', True,
                dict(fwhm=round(snew['fwhm_median'], 2), cov=round(snew.get('cov_w_median', float('nan')), 2),
                     v14_fwhm=round(sref['fwhm_median'], 2), v14_cov=round(sref.get('cov_w_median', float('nan')), 2)),
                'info', True)
        res_new = (m_new, pts_new)
        # G: ink colour per stroke component (from the ink layer)
        dims = []
        refs = {}
        vd = (style.get('defaults') or {}).get(f'{view}_{kind}') or {}
        if vd.get('ink_rgb'):
            refs['v14 dark ink (' + f'{view}_{kind}' + ')'] = vd['ink_rgb']
        refs['v14 dark ink (pooled)'] = (style.get('reference') or {}).get('ink_rgb', [20, 5.4, 3.5])
        if (style.get('reference') or {}).get('ink_crease_rgb'):
            refs['v14 crease ink (front hip V)'] = style['reference']['ink_crease_rgb']
        refs.update(extra_inks(view, kind))
        lab, n = ndi.label(inkA >= a.g_min_alpha, np.ones((3, 3)))
        worst = 0.0
        for i in range(1, n + 1):
            sel = lab == i
            if sel.sum() < 4:
                continue
            col = np.median(ink[..., :3][sel].astype(float), 0)
            des = {k: dl.delta_e(col, v) for k, v in refs.items()}
            kbest = min(des, key=des.get)
            ys, xs = np.nonzero(sel)
            dims.append(dict(bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                             rgb=[round(float(c)) for c in col], nearest=kbest, dE=round(des[kbest], 2)))
            worst = max(worst, des[kbest])
        if dims:
            add('G', 'ink colour dE76 to nearest v14 ink (worst stroke)', worst <= a.de_tol,
                dict(worst=round(worst, 2), strokes=dims[:40]), f'<= {a.de_tol}')
        if a.core_check:
            try:
                # this view's own measured warm interior inks (ink_refs_extra.json); else the crease brown
                warm_refs = {k: v for k, v in extra_inks(view, kind).items() if dl.luma(np.asarray(v, float)) > 25}
                if not warm_refs:
                    warm_refs = {k: v for k, v in refs.items() if dl.luma(np.asarray(v, float)) > 25}
                g2 = core_warmth(base, comp, inkA, lab, n, warm_refs, a.core_tol, fm)
                add('G2', f'composite core warmth vs warm v14 ink at same darkening (worst |dw|, tol {a.core_tol})',
                    g2['worst'] <= a.core_tol, g2, f'<= {a.core_tol}')
            except Exception as e:  # never break the gate for other users
                add('G2', 'composite core warmth', False, f'error: {e!r}', 'must run')
        if m_new is not None:
            ie_new = dl.ink_estimate(m_new)
            ie_ref = dl.ink_estimate(m_ref) if m_ref is not None else None
            if ie_new and ie_ref:
                add('G.i', 'composite core colour, darkest full-coverage profiles: new vs v14', True,
                    dict(new=[round(v) for v in ie_new['rgb']], v14=[round(v) for v in ie_ref['rgb']],
                         dE=round(dl.delta_e(ie_new['rgb'], ie_ref['rgb']), 2)), 'info', True)
    else:
        add('F', 'edge width / ink colour', True, 'no ink strokes in the layer (shade only): skipped', 'info', True)

    # crop sheets
    boxes = regions(change, H=H, W=W)
    sheets = dl.crop_sheet(base, comp, boxes, scale=a.scale)
    sheet_paths = []
    for i, s in enumerate(sheets):
        p = f'{out}_sheet_{i + 1:02d}.png'
        s.save(p)
        sheet_paths.append(p)

    req = [c for c in checks if not c['info']]
    passed = all(c['ok'] for c in req)
    print(f'gate: {os.path.basename(a.composite)} on {os.path.basename(a.base)} (view {view}, {kind})')
    for c in checks:
        tag = 'INFO' if c['info'] else ('pass' if c['ok'] else 'FAIL')
        v = c['value']
        if isinstance(v, dict):
            v = {k: x for k, x in v.items() if k not in ('bins', 'strokes')}
        print(f"  [{tag}] {c['key']:4s} {c['name']}: {v}   ({c['rule']})")
        if isinstance(c['value'], dict) and 'bins' in c['value']:
            for b in c['value']['bins']:
                print(f"           bin {b['bin']}: new {b['new_median']} (n {b['n_new']}) vs v14 {b['ref']} [{b['ref_src']}]")
        if isinstance(c['value'], dict) and 'strokes' in c['value']:
            for s in c['value']['strokes'][:12]:
                if 'rgb' in s:
                    print(f"           stroke {s['bbox']} rgb {s['rgb']} -> {s['nearest']} dE {s['dE']}")
                else:
                    print(f"           stroke {s['bbox']} core {s['core']} skin {s['skin']} gd {s['gd']} "
                          f"warmth {s['warmth']} vs {s['pred']} (dw {s['dw']:+.3f})")
    print(f'  crop sheets ({len(boxes)} regions): ' + (', '.join(sheet_paths) if sheet_paths else 'none'))
    print('RESULT:', 'PASS' if passed else 'FAIL')
    with open(out + '.json', 'w') as f:
        json.dump(dict(result='PASS' if passed else 'FAIL', base=os.path.abspath(a.base),
                       composite=os.path.abspath(a.composite), checks=checks, sheets=sheet_paths,
                       regions=[list(map(int, b)) for b in boxes]), f, indent=1, default=float)
    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
