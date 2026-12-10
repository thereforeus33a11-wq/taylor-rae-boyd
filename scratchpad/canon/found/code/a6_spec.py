#!/usr/bin/env python3
"""A6 spec items (fix round 2): gates for the items that exist only as code renders so far -- the rose, the heart, the
正 tally (12 inked marks plus the marker marks, marker vs ink colour), the tongue barbell and both nipple barbells.

They are checked against a REFERENCE COMPOSITE: the A2 (tattoos) or A3 (metal) render stamped on the candidate's own
base skin at its design anchor. So the call is

    check_spec(cand, base, items=None, n_marker=0) -> dict(ok, fails, items={...})

with `base` the same frame without the item (on B1: the bare skin before the tattoos and metal go on). Gates per item
(the same bars as the metal items in a6_checker): present (template NCC >= 0.93 within +-4 px), centre (shift <= 1 px),
colour (core dE2000 per px <= 4, mean colour <= 2.5), size (best scale within +-10%), edge energy (Laplacian ratio
0.85-1.60, softened / sharpened), faded (ink contrast against the base >= 0.6 of the reference's), side (asymmetric
items: the mirror image must not match better). The tally adds: every expected stroke present, inked 12 and marker N
counted by stroke, each present stroke's ink class (brush black vs blue-black marker) checked, no stroke at the next
marker places, and no extra dark mark anywhere in the tally box.

The tongue and nipple barbells have no A3 render yet. Their gates run here on code stand-ins drawn at the anchors (a
silver bar with two balls) so the gate itself is tested; once A3 lands, SPEC_REFS takes its sprites and anchors.

Run: nice python3 a6_spec.py -> found/checks/a6_spec_checks.json (benign and known-bad suites on a synthetic skin base)
"""
import sys, os, json, numpy as np, cv2
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from vec import Canvas, bez2
import a2_tattoos as A2

NCC_MIN, SHIFT_MAX, DE_ITEM, DE_MEAN, SIZE_TOL, EDGE_SOFT, EDGE_SHARP, FADED = 0.93, 1.0, 4.0, 2.5, 0.10, 0.78, 1.60, 0.6
# EDGE_SOFT is 0.78 here (0.85 for the art's metal in a6_checker): the spec items are crisp code renders, which a
# Lanczos 2x round trip softens to 0.82-0.91 while a blur of sigma 0.6 already drops them to <= 0.68
AX = 950.5
ANCH = json.load(open(os.path.join(FOUND, 'anchors_v2.json')))
TJ = json.load(open(os.path.join(FOUND, 'tattoos', 'tattoos.json')))
PAD = 40


class Crop:
    def __init__(self, rgb, box):
        x0, y0, x1, y1 = box
        self.box = box; self.rgb = rgb[y0:y1, x0:x1]
        self.lab = to_lab(self.rgb); self.L = self.lab[..., 0]


def _sprite(name):
    t = TJ['tattoos'][name]
    im = np.array(Image.open(guard(os.path.join(FOUND, 'tattoos', name + '_1x.png')))).astype(np.float32)
    rgba = np.dstack([im[..., :3], im[..., 3] / 255.0])
    return rgba, t['origin_1x']


def _tally_rgba(n_marker):
    layers, strokes = A2.tally_layers(n_marker)
    rgba, (x0, y0) = A2.render_layers(layers, 1)
    return rgba, (x0, y0), strokes


def _alpha_full(rgba, origin):
    a = np.zeros((H, W), np.float32); x0, y0 = int(round(origin[0])), int(round(origin[1]))
    a[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]] = rgba[..., 3]
    return a


# ---- metal stand-ins until A3 (silver bar + two balls, drawn anti-aliased at 4x) ----
def _draw_barbell(img, cx, cy, length, bar_w, ball_r, vertical=False):
    s = 4; r = length / 2 + ball_r + 3
    x0, y0, x1, y1 = int(cx - r), int(cy - r), int(cx + r + 1), int(cy + r + 1)
    yy, xx = np.mgrid[y0 * s:y1 * s, x0 * s:x1 * s] / s + 0.5 / s
    u, v = ((yy - cy), (xx - cx)) if vertical else ((xx - cx), (yy - cy))
    bar = (np.abs(u) <= length / 2) & (np.abs(v) <= bar_w / 2)
    balls = [(np.hypot(u - e, v) <= ball_r) for e in (-length / 2, length / 2)]
    a = (bar | balls[0] | balls[1]).astype(np.float32)
    t = np.clip(v / (2 * max(ball_r, bar_w)) + 0.5, 0, 1)
    col = 205 - 95 * t
    for e, bm in zip((-length / 2, length / 2), balls):
        hl = np.hypot(u - (e - ball_r * 0.35), v + ball_r * 0.35) < ball_r * 0.32
        col = np.where(bm & hl, 250, col)
        col = np.where(bm & (np.hypot(u - e, v) > ball_r - 0.9), 75, col)
    A = cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    Cc = cv2.resize((col * a).astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) / np.maximum(A, 1e-6)
    out = img.astype(np.float32).copy(); sub = out[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = sub * (1 - A[..., None]) + np.repeat(Cc[..., None], 3, 2) * A[..., None]
    af = np.zeros((H, W), np.float32); af[y0:y1, x0:x1] = A
    return np.clip(out, 0, 255).round().astype(np.uint8), af


PX_MM = ANCH['scale']['body_px_per_mm']
SPEC_REFS = {
    # name: kind, asymmetric?, how the reference composite is made
    'rose': dict(kind='ink', asym=True, sprite='rose'),
    'heart': dict(kind='ink', asym=False, sprite='heart'),
    'tally': dict(kind='ink', asym=True, sprite='tally'),
    'nipple_barbell_R': dict(kind='metal', asym=False, standin=True,
                             at=(ANCH['design_anchors']['nipple_R']['x'], ANCH['design_anchors']['nipple_R']['y']),
                             geom=dict(length=14 * PX_MM, bar_w=1.6 * PX_MM, ball_r=2.25 * PX_MM)),
    'nipple_barbell_L': dict(kind='metal', asym=False, standin=True,
                             at=(ANCH['design_anchors']['nipple_L']['x'], ANCH['design_anchors']['nipple_L']['y']),
                             geom=dict(length=14 * PX_MM, bar_w=1.6 * PX_MM, ball_r=2.25 * PX_MM)),
    # the tongue shows only with the mouth open (D8); its anchor comes from W3's mouth interior. Stand-in place: the
    # mouth centre (ARTICULATION_SPEC §2.2), drawn on a synthetic tongue-pink patch, to test the gate only
    'tongue_barbell': dict(kind='metal', asym=False, standin=True, at=(950.0, 446.0), vertical=True, patch=(205, 105, 112),
                           geom=dict(length=7 * 1.6, bar_w=1.6 * 1.6, ball_r=3.0 * 1.6)),
}


def reference(base, name, n_marker=0, shift=(0, 0)):
    """The reference composite for one spec item on `base`: (composite uint8, full-frame item alpha, extra).
    shift: draw the item that many px off its anchor (known-bad cases only)."""
    r = SPEC_REFS[name]
    if r.get('standin'):
        b = base.copy()
        if r.get('patch'):
            cx, cy = r['at']; b[int(cy) - 10:int(cy) + 11, int(cx) - 8:int(cx) + 9] = r['patch']
        comp, a = _draw_barbell(b, r['at'][0] + shift[0], r['at'][1] + shift[1], vertical=r.get('vertical', False), **r['geom'])
        return comp, a, dict(base=b)
    if name == 'tally':
        rgba, org, strokes = _tally_rgba(n_marker)
        org = (org[0] + shift[0], org[1] + shift[1])
        comp = A2.stamp(base, rgba, org)
        return np.clip(comp, 0, 255).round().astype(np.uint8), _alpha_full(rgba, org), dict(strokes=strokes, base=base)
    rgba, org = _sprite(r['sprite'])
    org = (org[0] + shift[0], org[1] + shift[1])
    comp = A2.stamp(base, rgba, org)
    return np.clip(comp, 0, 255).round().astype(np.uint8), _alpha_full(rgba, org), dict(base=base)


def _ncc(tpl, S_):
    r = cv2.matchTemplate(S_, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(r)
    return mx, loc, r


def item_gate(cand, comp, base, alpha, asym=False, kind='ink'):
    ys, xs = np.nonzero(alpha > 0.05)
    x0, y0, x1, y1 = xs.min() - 3, ys.min() - 3, xs.max() + 4, ys.max() + 4
    box = (x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD)
    C, R, B = Crop(cand, box), Crop(comp, box), Crop(base, box)
    ox, oy = PAD, PAD; w, h = x1 - x0, y1 - y0
    # matched on the item's own signal (candidate minus base, reference minus base), so a moved item is found as moved
    # even where the surroundings have strong edges (a patch, another item close by)
    sigR = (R.L - B.L).astype(np.float32); sigC = (C.L - B.L).astype(np.float32)
    tpl = sigR[oy:oy + h, ox:ox + w]
    s = 4
    S_ = sigC[oy - s:oy + h + s, ox - s:ox + w + s]
    al0 = alpha[box[1]:box[3], box[0]:box[2]]
    if kind == 'metal':
        # metal is opaque (normal over): matched on the candidate itself, masked to the metal, so an item lying over
        # other ink (the left barbell under the rose's lowest leaf) is found wherever it moved
        tplm = R.L[oy:oy + h, ox:ox + w].astype(np.float32); mk = (al0[oy:oy + h, ox:ox + w] > 0.3).astype(np.float32)
        r = np.nan_to_num(cv2.matchTemplate(C.L[oy - s:oy + h + s, ox - s:ox + w + s].astype(np.float32), tplm, cv2.TM_CCOEFF_NORMED, mask=mk),
                          nan=-1.0, posinf=-1.0, neginf=-1.0)
        _, ncc, _, loc = cv2.minMaxLoc(r)
    elif np.abs(S_).max() < 1.0:
        ncc, loc, r = 0.0, (s, s), np.zeros((2 * s + 1, 2 * s + 1), np.float32)
    else:
        ncc, loc, r = _ncc(tpl, S_)
    dx, dy = loc[0] - s, loc[1] - s
    def sub(a, b, c):
        den = a - 2 * b + c
        return 0.0 if abs(den) < 1e-9 else 0.5 * (a - c) / den
    lx, ly = loc
    sx = sub(r[ly, lx - 1], r[ly, lx], r[ly, lx + 1]) if 0 < lx < r.shape[1] - 1 else 0.0
    sy = sub(r[ly - 1, lx], r[ly, lx], r[ly + 1, lx]) if 0 < ly < r.shape[0] - 1 else 0.0
    sh = float(np.hypot(dx + sx, dy + sy))
    al = alpha[box[1]:box[3], box[0]:box[2]]
    core = al >= 0.6
    if core.sum() < 4: core = al >= 0.3
    cy_, cx_ = np.nonzero(core)
    yc, xc = cy_ + dy, cx_ + dx
    # thin ink lines and small code metal on skin: chroma smoothing (JPEG 4:2:0 and the like) moves each pixel's colour
    # toward the skin next to it but keeps the mean over the item and its anti-aliased rim. So the per-pixel dE is read
    # with a* and b* smoothed (sigma 1) on both sides and L* kept sharp, and the mean colour over alpha > 0.05 grown 1 px
    def chroma_soft(lab):
        out = lab.copy()
        for c in (1, 2): out[..., c] = cv2.GaussianBlur(lab[..., c], (0, 0), 1.0)
        return out
    Rs, Cs = chroma_soft(R.lab), chroma_soft(C.lab)
    de_raw = de2000(R.lab[cy_, cx_], C.lab[yc, xc])
    de_px = de2000(Rs[cy_, cx_], Cs[yc, xc])
    rg = cv2.dilate((al > 0.05).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    ry, rx = np.nonzero(rg)
    de_mean = float(de2000(R.lab[ry, rx].mean(0), C.lab[ry + dy, rx + dx].mean(0)))
    de_stat = float(de_px.mean())
    # faded: ink / metal contrast against the base
    dR = float(np.abs(B.L[cy_, cx_] - R.L[cy_, cx_]).mean()); dC = float(np.abs(B.L[cy_, cx_] - C.L[yc, xc]).mean())
    fade = dC / max(dR, 1e-6)
    # size
    best_sc, best_v, v1 = 1.0, -1, None
    big = sigC[oy - 10:oy + h + 10, ox - 10:ox + w + 10]
    for sc in (0.80, 0.85, 0.88, 0.90, 0.95, 1.0, 1.05, 1.10, 1.12, 1.15, 1.20):
        cxp, cyp = w / 2, h / 2
        M = cv2.getRotationMatrix2D((cxp + 10, cyp + 10), 0, sc)
        rp = sigR[oy - 10:oy + h + 10, ox - 10:ox + w + 10]
        t2 = cv2.warpAffine(rp, M, (rp.shape[1], rp.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        t2 = t2[10 - 2:10 + h + 2, 10 - 2:10 + w + 2]
        v, _, _ = _ncc(np.ascontiguousarray(t2), big) if np.abs(big).max() >= 1.0 else (0.0, None, None)
        if sc == 1.0: v1 = v
        if v > best_v: best_v, best_sc = v, sc
    size_flag = (abs(best_sc - 1) > SIZE_TOL + 1e-9) and (best_v - (v1 or 0) > 0.01)
    # edge energy
    mg = cv2.dilate((al > 0.05).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ix, iy = int(round(dx + sx)), int(round(dy + sy))
    lapR = np.abs(cv2.Laplacian(R.L.astype(np.float32), cv2.CV_32F))
    lapC = np.abs(cv2.Laplacian(np.roll(np.roll(C.L, -iy, 0), -ix, 1).astype(np.float32), cv2.CV_32F))
    er = float(lapC[mg].sum() / max(lapR[mg].sum(), 1e-6))
    out = dict(ncc=round(float(ncc), 4), shift=[round(dx + sx, 2), round(dy + sy, 2)], shift_px=round(sh, 2),
               de_px=round(float(de_raw.mean()), 2), de_px_gate=round(de_stat, 2), de_mean=round(de_mean, 2), fade=round(fade, 3), scale=best_sc,
               scale_gain=round(float(best_v - (v1 or 0)), 3), edge_ratio=round(er, 3))
    fails = []
    if ncc < NCC_MIN: fails.append('missing_or_changed')
    elif sh > SHIFT_MAX: fails.append('moved')
    if ncc >= NCC_MIN - 0.25:
        if de_stat > DE_ITEM or de_mean > DE_MEAN: fails.append('colour')
    if fade >= FADED:                                  # the edge gate runs whenever the item still has its contrast
        if er < EDGE_SOFT: fails.append('softened')
        elif er > EDGE_SHARP: fails.append('sharpened')
    if fade < FADED: fails.append('faded')
    if size_flag: fails.append('size')
    if asym:
        # the item's mirror image, looked for at the mirrored place on the other side
        mx_ = int(round(2 * AX - (box[0] + box[2]) / 2)); bw = box[2] - box[0]
        mbox = (mx_ - bw // 2, box[1], mx_ - bw // 2 + bw, box[3])
        if mbox[0] >= 0 and mbox[2] <= W:
            Cm = Crop(cand, mbox)
            v, _, _ = _ncc(np.ascontiguousarray(tpl[:, ::-1]), Cm.L[oy - s:oy + h + s, (bw - (ox + w)) - s:(bw - ox) + s].astype(np.float32))
            out['mirror_ncc'] = round(float(v), 3)
            if v >= 0.85 and ncc < NCC_MIN: fails.append('side_swapped')
    out['fails'] = fails
    return out


def _stroke_alpha(st, width):
    p0, p1, p2 = [np.asarray(p, float) for p in st['pts']]
    pts = bez2(p0, p1, p2, 40)
    xs, ys = pts[:, 0], pts[:, 1]
    x0, y0 = int(xs.min() - 8), int(ys.min() - 8); x1, y1 = int(xs.max() + 9), int(ys.max() + 9)
    cv = Canvas(x1 - x0, y1 - y0, x0, y0); cv.stroke(pts, np.full(len(pts), width))
    a = np.zeros((H, W), np.float32); a[y0:y1, x0:x1] = cv.alpha()
    return a


def tally_gate(cand, comp, base, n_marker):
    """Per-stroke count and ink class. The expected strokes are the 12 inked plus n_marker marker strokes; the next two
    marker places must stay bare; no other dark mark in the tally box."""
    strokes, _ = A2.tally_geometry(12 + n_marker + 2)
    al = [_stroke_alpha(s, 6.0 if s['index'] <= 12 else 3.4) for s in strokes]
    ys, xs = np.nonzero(sum(al) > 0.05)
    box = (xs.min() - 16, ys.min() - 16, xs.max() + 17, ys.max() + 17)
    C, R, B = Crop(cand, box), Crop(comp, box), Crop(base, box)
    sl = (slice(box[1], box[3]), slice(box[0], box[2]))
    A = [a[sl] for a in al]
    tot = sum(A)
    rec, fails = [], []
    ref_cls = {}
    for k, s in enumerate(strokes):
        core = (A[k] >= 0.5) & ((tot - A[k]) < 0.2)
        if core.sum() < 3: core = A[k] >= 0.5
        exp = s['index'] <= 12 + n_marker
        cls = 'ink' if s['index'] <= 12 else 'marker'
        dC = float((B.L[core] - C.L[core]).mean()); dR = float((B.L[core] - R.L[core]).mean())
        # ink class on the stroke's own colour shift against the base, over the stroke and its rim (alpha > 0.1 of this
        # stroke, no other stroke): the mean survives chroma smoothing; per unit of darkening, so a fainter copy of the
        # same ink reads the same
        rim = (A[k] > 0.1) & ((tot - A[k]) < 0.1)
        if rim.sum() < 3: rim = core
        dLc = max(float((B.L[rim] - C.L[rim]).mean()), 1e-3); dLr = max(float((B.L[rim] - R.L[rim]).mean()), 1e-3)
        ab_C = (C.lab[rim][:, 1:] - B.lab[rim][:, 1:]).mean(0) / dLc * 50; ab_R = (R.lab[rim][:, 1:] - B.lab[rim][:, 1:]).mean(0) / dLr * 50
        if exp: ref_cls.setdefault(cls, []).append(ab_R)
        rec.append(dict(index=s['index'], char=s['char'], stroke=s['stroke'], expected=exp, ink=cls,
                        drop=round(dC, 1), drop_ref=round(dR, 1), ab=[round(float(v), 1) for v in ab_C]))
    ink_ab = np.mean(ref_cls['ink'], 0)
    mk_ab = np.mean(ref_cls['marker'], 0) if 'marker' in ref_cls else (np.array([3.0, -9.0]) + ink_ab) / 2 + np.array([0, -4.0])
    drops_m = [r['drop_ref'] for r in rec if r['expected'] and r['ink'] == 'marker'] or [0.5 * np.median([r['drop_ref'] for r in rec if r['expected']])]
    n_ink = n_mk = 0
    for r in rec:
        if r['expected']:
            present = r['drop'] >= 0.5 * r['drop_ref']
        else:
            present = r['drop'] >= 0.5 * float(np.median(drops_m))
        r['present'] = bool(present)
        if not present:
            if r['expected']: fails.append(f'tally_stroke_missing:{r["index"]}')
            continue
        if not r['expected']:
            fails.append(f'tally_extra_mark_at_next_place:{r["index"]}'); continue
        ab = np.array(r['ab'])
        got = 'ink' if np.linalg.norm(ab - ink_ab) <= np.linalg.norm(ab - mk_ab) else 'marker'
        r['class'] = got
        if got != r['ink']: fails.append(f'tally_{r["ink"]}_drawn_as_{got}:{r["index"]}')
        if r['ink'] == 'ink': n_ink += 1
        else: n_mk += 1
    # any other dark mark in the box: darker than the reference composite by > 10 L*, outside every stroke (grown 3)
    known = cv2.dilate((tot > 0.05).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    m = ((R.L - C.L) > 10) & ~known
    n, lb, st, ce = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    extra = [dict(cx=float(ce[i][0] + box[0]), cy=float(ce[i][1] + box[1]), area=int(st[i, 4])) for i in range(1, n) if st[i, 4] >= 8]
    if extra: fails.append(f'tally_extra_mark:{len(extra)}')
    if n_ink != 12: fails.append(f'tally_inked_count:{n_ink}')
    if n_mk != n_marker: fails.append(f'tally_marker_count:{n_mk}/{n_marker}')
    return dict(inked_present=n_ink, marker_present=n_mk, marker_expected=n_marker, extra=extra, strokes=rec,
                ink_ab=[round(float(v), 1) for v in ink_ab], marker_ab=[round(float(v), 1) for v in mk_ab], fails=fails)


def check_spec(cand, base, items=None, n_marker=0, refs=None):
    """cand and base: front-frame RGB uint8. refs: optional precomputed {name: (comp, alpha, extra)}."""
    rep = dict(items={}, fails=[])
    for name, r in SPEC_REFS.items():
        if items and name not in items: continue
        comp, alpha, ex = refs[name] if refs and name in refs else reference(base, name, n_marker)
        b = ex.get('base', base)
        g = item_gate(cand, comp, b, alpha, r['asym'], r['kind'])
        if name == 'tally':
            tg = tally_gate(cand, comp, b, n_marker)
            g['tally'] = {k: v for k, v in tg.items() if k != 'fails'}
            g['fails'] = g['fails'] + tg['fails']
        rep['items'][name] = g
        rep['fails'] += [f'{name}:{f}' for f in g['fails']]
    rep['ok'] = not rep['fails']
    return rep


# ------------------------------------------------------------------ test suite
def synthetic_base(F):
    """The final with every spec item's place (grown 14 px) replaced by a smooth skin field (his belly skin colour, a
    soft shading gradient and fixed grain): bare skin to stamp on until B1 exists. Test fixture only, never saved."""
    out = F.astype(np.float32).copy()
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W]
    shade = 1 + 0.04 * np.sin(xx / 37.0) * np.cos(yy / 53.0)
    skin = np.array([241, 202, 186], np.float32)[None, None] * shade[..., None]
    m = np.zeros((H, W), bool)
    boxes = [TJ['tattoos'][n]['bbox_1x'] for n in ('rose', 'heart', 'tally_inked', 'tally_marker_demo4')]
    strokes, _ = A2.tally_geometry(20)
    sx = np.array([p for s in strokes for p in s['pts']])
    boxes.append([sx[:, 0].min(), sx[:, 1].min(), sx[:, 0].max(), sx[:, 1].max()])
    for nm in ('nipple_R', 'nipple_L'):
        d = ANCH['design_anchors'][nm]; boxes.append([d['x'] - 20, d['y'] - 12, d['x'] + 20, d['y'] + 12])
    for b in boxes:
        x0, y0, x1, y1 = [int(round(v)) for v in b]
        # the place and its mirror about the body centre line (the side tests look there)
        for (a0, a1) in ((x0, x1), (int(2 * AX - x1), int(2 * AX - x0))):
            m[max(y0 - 14 - PAD, 0):y1 + 15 + PAD, max(a0 - 14 - PAD, 0):a1 + 15 + PAD] = True
    out[m] = (skin + rng.normal(0, 1.0, (H, W, 3)))[m]
    return np.clip(out, 0, 255).round().astype(np.uint8)


def benign(img):
    out = {}
    up = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    out['lanczos_2x_roundtrip'] = cv2.resize(up, (W, H), interpolation=cv2.INTER_AREA)
    out['levels_plus3'] = np.clip(img.astype(int) + 3, 0, 255).astype(np.uint8)
    out['levels_minus3'] = np.clip(img.astype(int) - 3, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode('.jpg', np.ascontiguousarray(img[..., ::-1]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    out['jpeg_q92'] = np.ascontiguousarray(cv2.imdecode(buf, 1)[..., ::-1])
    rng = np.random.default_rng(11)
    out['grain_sigma1p5'] = np.clip(img.astype(np.float32) + rng.normal(0, 1.5, img.shape), 0, 255).round().astype(np.uint8)
    return out


def _blur_in(img, alpha, sigma):
    m = cv2.dilate((alpha > 0.05).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    bl = cv2.GaussianBlur(img, (0, 0), sigma); out = img.copy(); out[m] = bl[m]; return out


def _move(comp, base, alpha, dx, dy):
    m = cv2.dilate((alpha > 0.02).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    out = comp.copy(); out[m] = base[m]
    ys, xs = np.nonzero(m); out[ys + dy, xs + dx] = comp[ys, xs]
    return out


def _scale(comp, base, alpha, sc):
    ys, xs = np.nonzero(alpha > 0.02); cx, cy = xs.mean(), ys.mean()
    M = cv2.getRotationMatrix2D((cx, cy), 0, sc)
    m = cv2.dilate((alpha > 0.02).astype(np.uint8), np.ones((3, 3), np.uint8))
    w = cv2.warpAffine(comp, M, (W, H), flags=cv2.INTER_LINEAR); wm = cv2.warpAffine(m, M, (W, H)) > 0
    out = comp.copy(); out[m > 0] = base[m > 0]; out[wm] = w[wm]
    return out


def _mirror_to_other_side(comp, base, alpha):
    m = cv2.dilate((alpha > 0.02).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    out = comp.copy(); out[m] = base[m]
    ys, xs = np.nonzero(m); xm = (2 * AX - xs).astype(int)
    out[ys, xm] = comp[ys, xs]
    return out


def _recolour(comp, alpha, da, db):
    lab = to_lab(comp); m = alpha > 0.3
    lab[..., 1] += da * m; lab[..., 2] += db * m
    g = np.clip(cv2.cvtColor(np.ascontiguousarray(lab.astype(np.float32)), cv2.COLOR_LAB2RGB) * 255, 0, 255).round().astype(np.uint8)
    out = comp.copy(); out[m] = g[m]; return out


def main():
    F = load_rgb(FINAL)
    Bs = synthetic_base(F)
    N = 4
    # the full reference: every spec item stamped in order (tattoos first, metal on top); per item, `others` is the same
    # stamping with that item left out, so the item's own base already carries the other items
    def stack(skip=None):
        img = Bs.copy(); al_ = {}; ex_ = {}
        for nm in SPEC_REFS:
            if nm == skip:
                if nm == 'tongue_barbell':
                    cx, cy = SPEC_REFS[nm]['at']; img = img.copy(); img[int(cy) - 10:int(cy) + 11, int(cx) - 8:int(cx) + 9] = SPEC_REFS[nm]['patch']
                continue
            comp, al, ex = reference(img, nm, N); img = comp; al_[nm] = al; ex_[nm] = ex
        return img, al_, ex_
    full, AL, EX = stack()
    refs_full = {}
    for nm in SPEC_REFS:
        others, _, _ = stack(nm)
        refs_full[nm] = ((full, AL[nm], dict(base=others, **{k: v for k, v in EX[nm].items() if k != 'base'})), others)
    R_ = {nm: v[0] for nm, v in refs_full.items()}
    log = dict(thresholds=dict(NCC_MIN=NCC_MIN, SHIFT_MAX=SHIFT_MAX, DE_ITEM=DE_ITEM, DE_MEAN=DE_MEAN, SIZE_TOL=SIZE_TOL,
                               EDGE_SOFT=EDGE_SOFT, EDGE_SHARP=EDGE_SHARP, FADED=FADED),
               fixture='final_E2_MB with each spec item\'s place replaced by a smooth skin field (colour 241,202,186, +-4% shading, grain 1.0); '
                       'tattoos stamped from the A2 renders, the 正 tally with 4 marker marks; barbells are code stand-ins until A3',
               benign={}, bad={})
    def run(img, nm=None, items=None, n=N):
        return check_spec(img, None, items=items, n_marker=n, refs=R_ if n == N else None)
    r = run(full); log['benign']['reference_itself'] = dict(ok=r['ok'], fails=r['fails'], items=r['items'])
    print('reference', r['ok'], r['fails'])
    for k, img in benign(full).items():
        r = run(img); log['benign'][k] = dict(ok=r['ok'], fails=r['fails'],
                                               worst=dict(ncc=min(v['ncc'] for v in r['items'].values()), shift=max(v['shift_px'] for v in r['items'].values()),
                                                          de_px=max(v['de_px'] for v in r['items'].values()), edge=[min(v['edge_ratio'] for v in r['items'].values()), max(v['edge_ratio'] for v in r['items'].values())],
                                                          fade=min(v['fade'] for v in r['items'].values())))
        print('benign', k, r['ok'], r['fails'][:5])
    # known-bad
    bad = {}
    for nm in SPEC_REFS:
        (comp, al, ex), others = refs_full[nm]
        b0 = ex.get('base', others)
        bad[f'{nm}_removed'] = (b0, nm, f'{nm}:')
        mv, _, _ = reference(others, nm, N, shift=(2, 0))
        bad[f'{nm}_moved_2px'] = (mv, nm, f'{nm}:moved')
        bad[f'{nm}_blur_sigma1'] = (_blur_in(full, al, 1.0), nm, f'{nm}:')       # any gate of the item (small metal blurred
        # this hard also loses its contrast, so 'faded' fires and the edge gate stands down)
        bad[f'{nm}_blur_sigma0p8'] = (_blur_in(full, al, 0.8), nm, f'{nm}:softened')
        bad[f'{nm}_scaled_0p88'] = (_scale(full, b0, al, 0.88), nm, f'{nm}:')
    bad['rose_mirrored_to_his_right_pec'] = (_mirror_to_other_side(full, refs_full['rose'][1], refs_full['rose'][0][1]), 'rose', 'rose:')
    bad['tally_mirrored_to_his_right_thigh'] = (_mirror_to_other_side(full, refs_full['tally'][1], refs_full['tally'][0][1]), 'tally', 'tally:')
    bad['heart_scaled_1p12'] = (_scale(full, refs_full['heart'][1], refs_full['heart'][0][1], 1.12), 'heart', 'heart:')
    bad['rose_line_ink_blue'] = (_recolour(full, refs_full['rose'][0][1], -2, -14), 'rose', 'rose:colour')
    bad['nipple_barbell_L_gold'] = (_recolour(full, refs_full['nipple_barbell_L'][0][1], 6, 30), 'nipple_barbell_L', 'nipple_barbell_L:colour')
    bad['heart_faded_half'] = ((refs_full['heart'][1].astype(np.float32) * 0.5 + full.astype(np.float32) * 0.5).round().astype(np.uint8), 'heart', 'heart:')
    # tally specials
    (tc, ta, tex), tb = refs_full['tally']
    strokes = tex['strokes']
    def without(idx):
        a = _stroke_alpha([s for s in strokes if s['index'] == idx][0], 8.0)
        m = a > 0.02; out = full.copy(); out[m] = tb[m]
        # strokes crossing it stay
        rest = sum(_stroke_alpha(s, 6.0 if s['index'] <= 12 else 3.4) for s in strokes if s['index'] != idx) > 0.3
        out[m & rest] = full[m & rest]; return out
    bad['tally_inked_stroke_7_removed'] = (without(7), 'tally', 'tally:tally_stroke_missing:7')
    bad['tally_marker_stroke_15_removed'] = (without(15), 'tally', 'tally:tally_stroke_missing:15')
    # an extra marker mark at the next place (17)
    st17 = A2.tally_geometry(17)[0][-1]
    L17 = A2.Layer('x', A2.MARKER, 0.86); p0, p1, p2 = [np.asarray(p, float) for p in st17['pts']]; L17.stroke(bez2(p0, p1, p2, 40), np.full(40, 3.2))
    rg, org = A2.render_layers([L17], 1)
    bad['tally_extra_marker_17th'] = (np.clip(A2.stamp(full, rg, org), 0, 255).round().astype(np.uint8), 'tally', 'tally:tally_extra_mark')
    # an inked stroke drawn in marker colour (stroke 3) and a marker stroke drawn in brush ink (stroke 14)
    def redraw(idx, colour, width, op):
        out = without(idx)
        s = [q for q in strokes if q['index'] == idx][0]
        Lx = A2.Layer('x', colour, op); p0, p1, p2 = [np.asarray(p, float) for p in s['pts']]; Lx.stroke(bez2(p0, p1, p2, 40), np.full(40, width))
        rg, org = A2.render_layers([Lx], 1)
        return np.clip(A2.stamp(out, rg, org), 0, 255).round().astype(np.uint8)
    bad['tally_inked_stroke_3_in_marker'] = (redraw(3, A2.MARKER, 5.5, 0.86), 'tally', 'tally:')
    bad['tally_marker_stroke_14_in_brush_ink'] = (redraw(14, A2.INK_BRUSH, 3.2, 0.96), 'tally', 'tally:tally_marker_drawn_as_ink:14')
    # a stray dark dot inside the tally box
    from a6_checker import draw_ink
    s5 = [q for q in strokes if q['index'] == 5][0]['pts'][2]
    bad['tally_stray_dot'] = (draw_ink(full, float(s5[0]) + 22, float(s5[1]) + 18, 3, 'dot', (30, 26, 30), 0.9), 'tally', 'tally:tally_extra_mark')
    caught = 0
    for k, (img, nm, want) in bad.items():
        r = run(img, items=[nm])
        hit = [f for f in r['fails'] if f.startswith(want)]
        log['bad'][k] = dict(caught=bool(hit), want=want, fails=r['fails'][:8])
        caught += bool(hit)
        print('bad', k, 'CAUGHT' if hit else 'MISSED', r['fails'][:5])
    # the marker count must follow the look state: the same picture checked as 3 markers expected fails, as 5 too
    for n_exp in (3, 5):
        r = check_spec(full, None, items=['tally'], n_marker=n_exp,
                       refs={'tally': reference(refs_full['tally'][1], 'tally', n_exp)})
        hit = [f for f in r['fails'] if 'tally_marker_count' in f or 'tally_extra_mark' in f or 'tally_stroke_missing' in f]
        log['bad'][f'tally_4_markers_checked_as_{n_exp}'] = dict(caught=bool(hit), fails=r['fails'][:8])
        caught += bool(hit)
        print('bad', f'tally 4 markers checked as {n_exp}', 'CAUGHT' if hit else 'MISSED', r['fails'][:4])
    fa = sum(not v['ok'] for v in log['benign'].values())
    log['summary'] = dict(false_alarms=fa, benign_tests=len(log['benign']), caught=caught, known_bad=len(log['bad']),
                          items=list(SPEC_REFS), standins=[k for k, v in SPEC_REFS.items() if v.get('standin')],
                          note='the barbell gates run on code stand-ins until the A3 metal kit lands; their anchors are E (nipples) or '
                               'pending W3 (tongue, mouth open only)')
    print(log['summary'])
    save_json(log, FOUND, 'checks', 'a6_spec_checks.json')


if __name__ == '__main__':
    main()
