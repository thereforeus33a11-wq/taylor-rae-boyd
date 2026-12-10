#!/usr/bin/env python3
"""A6: per-item checker v2 for the front frame (1936x2903, 1x).

check(cand_rgb, base_rgb=None, edit_mask=None, mode='paste') -> report dict with ok / fails.

Gates (each item of the anchor table, reference = final_E2_MB):
  present   template NCC of the reference item patch, searched +-4 px, >= NCC_MIN
  centre    best-match shift <= 1 px
  colour    mean per-pixel dE2000 over the item mask (at the matched place) <= DE_ITEM, and the item's mean colour
            dE2000 <= DE_MEAN
  size      best template scale in 0.80..1.20 must be within +-10% (only when it beats scale 1 by a margin)
  side      asymmetric items: the mirrored template must not match better on the other side (diagnosis for a swap)
  extra     no new neutral metal blob anywhere in the figure that the reference does not have
  outside   with base + edit_mask: zero changed pixels outside the mask
  restore   mode='restore' (a step that claims to keep the design: upscale, clean-up): inside the edit mask no
            invented edges, no new fine texture, the sticker outline band unchanged, freckles not ringed
Thresholds were set on the four finals, T8_E2 and T5 (0 false alarms) and two benign restores (waifu2x-swin
2x and a Lanczos 2x round trip), then run on the known-bad outputs and synthetic breaks (see main()).
"""
import sys, os, json, glob, numpy as np, cv2
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from detect import Frame, detect_item, metal_candidates, freckles
from items_def import ITEMS

NCC_MIN, SHIFT_MAX, DE_ITEM, DE_MEAN, SIZE_TOL = 0.93, 1.0, 4.0, 2.5, 0.10
# fix round 2: change inside the item. v2 missed softened metal (an item re-rendered or blurred in place by sigma 0.8-1.0
# keeps NCC >= 0.98 and its mean colour). The gate is the edge energy of the item: the sum of |Laplacian(L*)| over the
# item mask grown 2 px, candidate / reference, at the matched place. Tuned on the benign set (9 whole-frame probes incl.
# the Lanczos 2x round trip, JPEG q92 and +-3 levels; the other looks; the two waifu2x-swin face restores): the ratio
# stays in 0.880-1.385 on every item (low end: Lanczos round trip on the choker's outer spike; high end: unsharp 0.5 on
# the right ear hoop). Blur sigma 0.6 in place gives <= 0.823 on every item, sigma 0.8 <= 0.724, sigma 1.0 <= 0.640.
EDGE_SOFT, EDGE_SHARP = 0.85, 1.60
ASYM = {'nose_hoop', 'brow_stud', 'ear_ball_L', 'swoosh_R', 'swoosh_L'}
AX = 950.5                                       # body centre line (mirror axis for side tests)
# fix round 1: an edge only counts as new where the base had no edge within 1 px AND the base's gradient there (3x3
# max) is below EDGE_GRAD_RATIO x the candidate's. v1 counted edges that merely crossed the fixed Canny threshold after
# a +-3 level shift or a resample (whole-frame +3 levels hit 29 new edges in one tile against a limit of 24). With the
# ratio test every benign case scores 0-1, so the gates drop to the plan's 1% bar and 8 per tile.
EDGE_GRAD_RATIO = 0.9
RESTORE = dict(new_edge_share=0.01, tile_new_edges=8, hf_tile_ratio=2.2, hf_tiles=3, outline_de=3.0, freckle_ring=1.2)

_REF = {}
REF_PATH = FINAL      # re-point with set_reference() once the A3 metal kit rebuilds the navel top ball (finding 1)


def set_reference(path):
    """Use another front-frame reference (e.g. the final with the A3-rebuilt navel ball). Clears the cache."""
    global REF_PATH
    REF_PATH = path; _REF.clear()


def ref():
    if not _REF:
        R = Frame(load_rgb(REF_PATH))
        recs = {}
        for it in ITEMS:
            d = detect_item(R, it)
            comp, (x0, y0) = d['mask']
            m = np.zeros(R.L.shape, bool); m[y0:y0 + comp.shape[0], x0:x0 + comp.shape[1]] = comp
            recs[it['id']] = dict(it=it, d=d, mask=m)
        allm = np.zeros(R.L.shape, bool)
        for r in recs.values(): allm |= r['mask']
        cands = metal_candidates(R, R.fig)
        cm = np.zeros(R.L.shape, bool)
        for c in cands:
            x0, y0, x1, y1 = c['bbox']; cm[y0:y1 + 1, x0:x1 + 1] = True
        _REF.update(R=R, recs=recs, allmask=allm, cand_mask=cv2.dilate(cm.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0,
                    dark_mask=_dark_mask(R),
                    known_diff=cv2.dilate(allm.astype(np.uint8), np.ones((2 * EXTRA['known_grow'] + 1,) * 2, np.uint8)) > 0)
    return _REF


def _match(tplL, SL):
    r = cv2.matchTemplate(SL, tplL, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(r)
    return mx, loc, r


def item_check(C, rec, R):
    it, d = rec['it'], rec['d']
    x0, y0, x1, y1 = d['bbox']; pad, s = 3, 4
    x0 -= pad; y0 -= pad; x1 += pad + 1; y1 += pad + 1
    tpl = R.L[y0:y1, x0:x1].astype(np.float32)
    S_ = C.L[y0 - s:y1 + s, x0 - s:x1 + s].astype(np.float32)
    ncc, loc, r = _match(tpl, S_)
    dx, dy = loc[0] - s, loc[1] - s
    def sub(a, b, c):
        den = a - 2 * b + c
        return 0.0 if abs(den) < 1e-9 else 0.5 * (a - c) / den
    lx, ly = loc
    sx = sub(r[ly, lx - 1], r[ly, lx], r[ly, lx + 1]) if 0 < lx < r.shape[1] - 1 else 0.0
    sy = sub(r[ly - 1, lx], r[ly, lx], r[ly + 1, lx]) if 0 < ly < r.shape[0] - 1 else 0.0
    sh = float(np.hypot(dx + sx, dy + sy))
    # colour is read on the item core: the mask eroded by 1 px and neutral in the reference (the anti-aliased rim
    # takes the surrounding skin shade and legitimately follows skin repaints)
    m = (cv2.erode(rec['mask'].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (R.C < it['cmax'])
    if m.sum() < 4: m = rec['mask']
    ys, xs = np.nonzero(m)
    yc = np.clip(ys + dy, 0, C.H - 1); xc = np.clip(xs + dx, 0, C.W - 1)
    de_px = de2000(R.lab[ys, xs], C.lab[yc, xc])
    de_mean = float(de2000(R.lab[ys, xs].mean(0), C.lab[yc, xc].mean(0)))
    # scale search (size): template resized about its centre, NCC in a wider window
    best_sc, best_v, v1 = 1.0, -1, None
    big = C.L[y0 - 8:y1 + 8, x0 - 8:x1 + 8].astype(np.float32)
    for sc in (0.80, 0.85, 0.90, 0.95, 1.0, 1.05, 1.10, 1.15, 1.20):
        t2 = cv2.resize(tpl, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        if t2.shape[0] > big.shape[0] or t2.shape[1] > big.shape[1] or min(t2.shape) < 4: continue
        v, _, _ = _match(t2, big)
        if sc == 1.0: v1 = v
        if v > best_v: best_v, best_sc = v, sc
    size_flag = (abs(best_sc - 1) > SIZE_TOL + 1e-9) and (best_v - (v1 or 0) > 0.02)
    # edge energy inside the item (fix round 2): softened or over-sharpened metal / ink
    ix, iy = int(round(dx + sx)), int(round(dy + sy))
    mg = cv2.dilate(rec['mask'].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    gy_, gx_ = np.nonzero(mg)
    by0, by1, bx0, bx1 = gy_.min() - 2, gy_.max() + 3, gx_.min() - 2, gx_.max() + 3
    lapR = np.abs(cv2.Laplacian(R.L[by0:by1, bx0:bx1].astype(np.float32), cv2.CV_32F))
    lapC = np.abs(cv2.Laplacian(C.L[by0 + iy:by1 + iy, bx0 + ix:bx1 + ix].astype(np.float32), cv2.CV_32F))
    mloc = mg[by0:by1, bx0:bx1]
    edge_ratio = float(lapC[mloc].sum() / max(lapR[mloc].sum(), 1e-6))
    de_p95 = float(np.percentile(de_px, 95))
    out = dict(ncc=round(float(ncc), 4), shift=[round(dx + sx, 2), round(dy + sy, 2)], shift_px=round(sh, 2),
               de_px=round(float(de_px.mean()), 2), de_mean=round(de_mean, 2), scale=best_sc,
               scale_gain=round(float(best_v - (v1 or 0)), 3), edge_ratio=round(edge_ratio, 3), de_p95=round(de_p95, 2))
    fails = []
    if ncc < NCC_MIN: fails.append('missing_or_changed')
    elif sh > SHIFT_MAX: fails.append('moved')
    if ncc >= NCC_MIN - 0.25:
        if de_px.mean() > DE_ITEM or de_mean > DE_MEAN: fails.append('colour')
    if size_flag: fails.append('size')
    if ncc >= NCC_MIN - 0.25:
        if edge_ratio < EDGE_SOFT: fails.append('softened')
        elif edge_ratio > EDGE_SHARP: fails.append('sharpened')
    if it['id'] in ASYM:
        # the mirror image of the item, looked for around the mirrored place
        mx_ = int(round(2 * AX - (x0 + x1) / 2)); w_, h_ = x1 - x0, y1 - y0
        X0 = max(mx_ - w_ // 2 - 10, 0); Y0 = max(y0 - 10, 0)
        win = C.L[Y0:y1 + 10, X0:X0 + w_ + 20].astype(np.float32)
        if win.shape[0] >= h_ and win.shape[1] >= w_:
            v, _, _ = _match(np.ascontiguousarray(tpl[:, ::-1]), win)
            out['mirror_ncc'] = round(float(v), 3)
            if v >= 0.85 and ncc < NCC_MIN: fails.append('side_swapped')
    out['fails'] = fails
    return out


EXTRA_MIN_AREA, EXTRA_OUTLINE_MED = 20, 10.0
# v2 extra-item scan (fix round 1). The v1 neutral scan only saw blobs with L* > 40 and skipped anything inside the
# reference's own grey areas (nose shading, undercut, ears, mouth line), so dark studs, dark ink and new metal on the
# nose, lips and ears went unseen. Two scans are added:
#   diff  per-pixel dE2000 against the reference (the base when one is given, else the final), outside the known
#         item masks: a blob of changed pixels that became neutral (metal, black, grey ink) or darker and less
#         coloured (ink on skin), with item-level contrast (mean dE of the blob).
#   dark  compact black/dark-neutral blobs ringed by skin that the reference does not have (covers zones with no
#         reference content, e.g. skin first shown on B1; pass `allow` there for nails, nipples and body hair).
EXTRA = dict(dE_min=8.0, min_area=6, comp_dE_mean=14.0, known_grow=5, item_cmax=18.0, darker=12.0,
             dark_lmax=48.0, dark_cmax=18.0, dark_amin=6, dark_amax=600, dark_ring_skin=0.6, skin_cmin=8.0, skin_lmin=55.0)


def fast_de(C, D, pre=4.0):
    """dE2000 per pixel, computed only where the plain Lab distance exceeds `pre` (0 elsewhere)."""
    d76 = np.sqrt(((C.lab - D.lab) ** 2).sum(-1))
    dE = np.zeros(d76.shape, np.float32)
    ys, xs = np.nonzero(d76 > pre)
    if len(ys): dE[ys, xs] = de2000(D.lab[ys, xs], C.lab[ys, xs])
    return dE


def _dark_blobs(fr, region):
    e = EXTRA
    m = region & fr.interior & (fr.L < e['dark_lmax']) & (fr.C < e['dark_cmax'])
    n, lb, st, ce = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    skin = (fr.C > e['skin_cmin']) & (fr.L > e['skin_lmin'])
    out = []
    for i in range(1, n):
        a = st[i, 4]
        if not (e['dark_amin'] <= a <= e['dark_amax']): continue
        x, y, w, h = st[i, :4]
        sl = (slice(max(y - 3, 0), y + h + 3), slice(max(x - 3, 0), x + w + 3))
        comp = (lb[sl] == i).astype(np.uint8)
        ring = (cv2.dilate(comp, np.ones((5, 5), np.uint8)) > 0) & (comp == 0)
        fr_ = float(skin[sl][ring].mean()) if ring.any() else 0.0
        if fr_ < e['dark_ring_skin']: continue
        out.append(dict(cx=float(ce[i][0]), cy=float(ce[i][1]), area=int(a), bbox=[int(x), int(y), int(x + w - 1), int(y + h - 1)],
                        skin_ring=round(fr_, 2), via='dark'))
    return out


def _dark_mask(fr):
    """Pixels that are already dark and neutral in a reference (with slack, grown 2 px): a dark blob of the candidate
    lying mostly on them is the reference's own line work, nostril, mouth or fang, however its threshold shape moves."""
    e = EXTRA
    m = fr.fig & (fr.L < e['dark_lmax'] + 12) & (fr.C < e['dark_cmax'] + 6)
    return cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0


def diff_blobs(C, D, region):
    e = EXTRA
    dE = fast_de(C, D)
    itemlike = (C.C < e['item_cmax']) | ((C.L < D.L - e['darker']) & (C.C < D.C + 2))
    m = (dE > e['dE_min']) & itemlike & region
    n, lb, st, ce = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    out, near = [], []
    for i in range(1, n):
        a = st[i, 4]
        if a < e['min_area']: continue
        x, y, w, h = st[i, :4]
        comp = lb[y:y + h, x:x + w] == i
        dm = float(dE[y:y + h, x:x + w][comp].mean())
        rec = dict(cx=float(ce[i][0]), cy=float(ce[i][1]), area=int(a), bbox=[int(x), int(y), int(x + w - 1), int(y + h - 1)],
                   dE_mean=round(dm, 1), dE_max=round(float(dE[y:y + h, x:x + w][comp].max()), 1), via='diff')
        (out if dm >= e['comp_dE_mean'] else near).append(rec)
    return out, near


def extra_items(C, R, allmask, D=None, look=None, new_zone=None, allow=None, info=None):
    """New items anywhere in the figure. D: the diff reference Frame (default R). look: zones where the candidate is
    a different look by design (other eyes/mouth drawings), skipped by the diff scan only. new_zone: skin with no
    reference content (diff scan skipped there; the neutral and dark scans still run). allow: expected dark features
    inside new_zone (nails, nipples, body hair) that the dark scan must not report."""
    rf = ref(); D = R if D is None else D
    out = []
    # (v1) neutral, mid-to-light blob with a highlight or rim, not in the reference
    cands = [c for c in metal_candidates(C, C.fig) if c['area'] >= EXTRA_MIN_AREA]
    dol = cv2.distanceTransform((~C.outline).astype(np.uint8), cv2.DIST_L2, 5)
    cands = [c for c in cands if np.median(dol[c['bbox'][1]:c['bbox'][3] + 1, c['bbox'][0]:c['bbox'][2] + 1]) >= EXTRA_OUTLINE_MED]
    known = cv2.dilate(allmask.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    refm = rf['cand_mask']
    for c in cands:
        x0, y0, x1, y1 = c['bbox']
        if known[y0:y1 + 1, x0:x1 + 1].any() or refm[y0:y1 + 1, x0:x1 + 1].mean() > 0.5:
            continue
        rL = R.L[y0:y1 + 1, x0:x1 + 1]; cL = C.L[y0:y1 + 1, x0:x1 + 1]
        if np.abs(rL - cL).mean() < 3.0: continue
        bm = np.zeros((y1 - y0 + 7, x1 - x0 + 7), np.uint8)
        sub = (C.C[y0 - 3:y1 + 4, x0 - 3:x1 + 4] < 12) & (C.L[y0 - 3:y1 + 4, x0 - 3:x1 + 4] > 40)
        bm[:sub.shape[0], :sub.shape[1]] = sub
        ring = (cv2.dilate(bm, np.ones((5, 5), np.uint8)) > 0) & (bm == 0)
        Lw = C.L[y0 - 3:y1 + 4, x0 - 3:x1 + 4]
        ring = ring[:Lw.shape[0], :Lw.shape[1]]; inside = bm[:Lw.shape[0], :Lw.shape[1]] > 0
        spread = float(np.percentile(Lw[inside], 95) - np.percentile(Lw[inside], 5)) if inside.sum() > 4 else 0.0
        edge = float(abs(Lw[inside].mean() - Lw[ring].mean())) if ring.any() and inside.any() else 0.0
        c['spread'], c['edge'] = round(spread, 1), round(edge, 1)
        if spread < 18 and edge < 8: continue
        c['via'] = 'neutral'; out.append(c)
    # (v2) diff against the reference, outside the known items, the look zones and any new zone
    reg = C.fig & ~rf['known_diff']
    if look is not None: reg &= ~look
    if new_zone is not None: reg &= ~new_zone
    dif, near = diff_blobs(C, D, reg)
    out += dif
    if info is not None:
        info['diff_near_max'] = max([b['dE_mean'] for b in near], default=0.0)
        info['diff_near_n'] = len(near)
    # (v2) dark compact blob ringed by skin, absent from the reference (and from D)
    dm = rf['dark_mask'] if D is R else (rf['dark_mask'] | _dark_mask(D))
    if new_zone is not None: dm = dm & ~new_zone
    for c in _dark_blobs(C, C.fig & ~rf['known_diff']):
        x0, y0, x1, y1 = c['bbox']
        if dm[y0:y1 + 1, x0:x1 + 1].mean() > 0.5: continue          # bbox mostly on the reference's own dark pixels
        if allow is not None and allow[int(c['cy']), int(c['cx'])]: continue
        if look is not None and look[int(c['cy']), int(c['cx'])]: continue
        out.append(c)
    # one report per place
    merged = []
    for c in sorted(out, key=lambda c: -c['area']):
        if any(abs(c['cx'] - m['cx']) < 8 and abs(c['cy'] - m['cy']) < 8 for m in merged):
            for m in merged:
                if abs(c['cx'] - m['cx']) < 8 and abs(c['cy'] - m['cy']) < 8 and c['via'] not in m['via']:
                    m['via'] += '+' + c['via']
            continue
        merged.append(dict(c))
    return merged


def _edges(L):
    u = np.clip(L * 2.55, 0, 255).astype(np.uint8)
    return cv2.Canny(cv2.GaussianBlur(u, (0, 0), 0.8), 40, 90) > 0


def _grad(L):
    g = cv2.GaussianBlur(np.asarray(L, np.float32), (0, 0), 0.8)
    return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))


def restore_check(C, B, emask):
    """Design kept inside the edit mask: invented edges, new fine texture, outline band, freckle rings."""
    res = {}
    ys, xs = np.nonzero(emask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    inner = cv2.erode(emask.astype(np.uint8), np.ones((9, 9), np.uint8))[y0:y1, x0:x1] > 0   # crop borders aside
    eC = _edges(C.L[y0:y1, x0:x1]); eB = _edges(B.L[y0:y1, x0:x1])
    nearB = cv2.dilate(eB.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    gB = cv2.dilate(_grad(B.L[y0:y1, x0:x1]), np.ones((3, 3), np.uint8)); gC = _grad(C.L[y0:y1, x0:x1])
    new = eC & ~nearB & inner & (gB < EDGE_GRAD_RATIO * gC)
    res['new_edge_share'] = round(float(new.sum() / max((eC & inner).sum(), 1)), 4)
    T_ = 16
    tiles = []
    hfC = np.abs(cv2.Laplacian(C.L[y0:y1, x0:x1].astype(np.float32), cv2.CV_32F))
    hfB = np.abs(cv2.Laplacian(B.L[y0:y1, x0:x1].astype(np.float32), cv2.CV_32F))
    n_hf, max_new = 0, 0
    for ty in range(0, y1 - y0 - T_ + 1, T_):
        for tx in range(0, x1 - x0 - T_ + 1, T_):
            if not inner[ty:ty + T_, tx:tx + T_].all(): continue
            nn = int(new[ty:ty + T_, tx:tx + T_].sum()); max_new = max(max_new, nn)
            a, b = hfC[ty:ty + T_, tx:tx + T_].mean(), hfB[ty:ty + T_, tx:tx + T_].mean()
            if a > RESTORE['hf_tile_ratio'] * b + 0.6: n_hf += 1
    res['tile_new_edges_max'] = max_new; res['hf_tiles'] = n_hf
    ol = B.outline[y0:y1, x0:x1] & inner
    if ol.sum() > 30:
        res['outline_de'] = round(float(de2000(B.lab[y0:y1, x0:x1][ol], C.lab[y0:y1, x0:x1][ol]).mean()), 2)
    fb = [f for f in freckles(B, (x0, y0, x1, y1)) if emask[int(f[1]), int(f[0])]]
    if fb:
        rings = []
        for (fx, fy, a) in fb:
            xi, yi = int(round(fx)), int(round(fy))
            # centre-minus-rim lightness: a ring has a lighter centre than its rim
            cb = B.L[yi - 1:yi + 2, xi - 1:xi + 2].mean() - B.L[yi - 3:yi + 4, xi - 3:xi + 4].mean()
            cc = C.L[yi - 1:yi + 2, xi - 1:xi + 2].mean() - C.L[yi - 3:yi + 4, xi - 3:xi + 4].mean()
            rings.append(cc - cb)
        res['freckle_ring'] = round(float(np.median(rings)), 2); res['freckles'] = len(fb)
    fails = []
    if res['new_edge_share'] > RESTORE['new_edge_share']: fails.append('invented_edges')
    if res['tile_new_edges_max'] > RESTORE['tile_new_edges']: fails.append('invented_edges_local')
    if res['hf_tiles'] >= RESTORE['hf_tiles']: fails.append('new_texture')
    if res.get('outline_de', 0) > RESTORE['outline_de']: fails.append('outline_changed')
    if res.get('freckle_ring', 0) > RESTORE['freckle_ring']: fails.append('freckles_ringed')
    res['fails'] = fails
    return res


def check(cand, base=None, edit_mask=None, mode='paste', items=None, look=None, new_zone=None, allow=None, diff_ref=None, spec=None):
    """diff_ref: the image new items are judged against (default: base if given, else the reference final).
    The diff scan needs pixel registration with it (a front-frame piece, or a view after WARP to its own base).
    spec: dict(base=<the same frame without the spec items>, n_marker=<marker marks in the look state>, items=[...])
    runs the spec-item gates (rose, heart, 正 tally, tongue and nipple barbells; a6_spec.check_spec) too."""
    rf = ref(); R = rf['R']
    C = Frame(cand)
    rep = dict(items={}, fails=[])
    for iid, rec in rf['recs'].items():
        if items and iid not in items: continue
        if edit_mask is not None and base is not None and not edit_mask[rec['mask']].any():
            continue                                    # untouched item: covered by the outside-mask diff
        r = item_check(C, rec, R)
        rep['items'][iid] = r
        rep['fails'] += [f'{iid}:{f}' for f in r['fails']]
    D = Frame(diff_ref) if diff_ref is not None else (Frame(base) if base is not None else None)
    info = {}
    ex = extra_items(C, R, rf['allmask'], D=D, look=look, new_zone=new_zone, allow=allow, info=info)
    if edit_mask is not None:
        ex = [e for e in ex if edit_mask[int(e['cy']), int(e['cx'])]]
    rep['extra'] = ex; rep['extra_info'] = info
    rep['fails'] += [f'extra_item@{int(e["cx"])},{int(e["cy"])}' for e in ex]
    if base is not None:
        B = base
        diff = np.abs(cand.astype(int) - B.astype(int)).max(2) > 0
        if edit_mask is not None:
            n_out = int((diff & ~edit_mask).sum()); rep['changed_outside_mask'] = n_out
            if n_out: rep['fails'].append(f'changed_outside_mask:{n_out}')
        if mode == 'restore':
            em = edit_mask if edit_mask is not None else np.ones(diff.shape, bool)
            rr = restore_check(C, Frame(B), em)
            rep['restore'] = rr
            rep['fails'] += ['restore:' + f for f in rr['fails']]
    if spec is not None:
        import a6_spec
        sp = a6_spec.check_spec(cand, spec['base'], items=spec.get('items'), n_marker=spec.get('n_marker', 0))
        rep['spec'] = sp['items']; rep['fails'] += sp['fails']
    rep['ok'] = not rep['fails']
    return rep


# ------------------------------------------------------------------ test suite
def _paste(base, patch, box):
    out = base.copy(); x0, y0, x1, y1 = box
    out[y0:y1, x0:x1] = patch[:y1 - y0, :x1 - x0]
    return out


def _boxmask(box):
    m = np.zeros((H, W), bool); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = True
    return m


# ---- drawn breaks (fix round 1): small metal and ink drawn in code, anti-aliased at 4x ----
def _blend(img, box, A, col):
    out = img.astype(np.float32).copy(); x0, y0, x1, y1 = box
    sub = out[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = sub * (1 - A[..., None]) + col * A[..., None]
    return np.clip(out, 0, 255).round().astype(np.uint8)


def draw_stud(img, cx, cy, r, kind='silver'):
    s = 4; x0, y0, x1, y1 = int(cx - r - 3), int(cy - r - 3), int(cx + r + 4), int(cy + r + 4)
    yy, xx = np.mgrid[y0 * s:y1 * s, x0 * s:x1 * s] / s + 0.5 / s
    d = np.hypot(xx - cx, yy - cy); a = (d <= r).astype(np.float32)
    t = np.clip(((xx - cx) + (yy - cy)) / (2 * r) + 0.5, 0, 1)
    base, hl, rim = ((200 - 110 * t), 255, 70) if kind == 'silver' else ((40 - 25 * t), 150, 10)
    col = np.where(np.hypot(xx - (cx - r * 0.35), yy - (cy - r * 0.35)) < r * 0.3, hl, base)
    col = np.where(d > r - 1.0, rim, col)
    A = cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    Cc = cv2.resize((col * a).astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) / np.maximum(A, 1e-6)
    return _blend(img, (x0, y0, x1, y1), A, np.repeat(Cc[..., None], 3, 2))


def draw_ring(img, cx, cy, r, th=1.8, kind='silver'):
    s = 4; x0, y0, x1, y1 = int(cx - r - 4), int(cy - r - 4), int(cx + r + 5), int(cy + r + 5)
    yy, xx = np.mgrid[y0 * s:y1 * s, x0 * s:x1 * s] / s + 0.5 / s
    a = (np.abs(np.hypot(xx - cx, yy - cy) - r) <= th / 2).astype(np.float32)
    ang = np.arctan2(yy - cy, xx - cx)
    col = (150 + 70 * np.cos(ang + 2.3)) if kind == 'silver' else (30 + 15 * np.cos(ang + 2.3))
    A = cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    Cc = cv2.resize((col * a).astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) / np.maximum(A, 1e-6)
    return _blend(img, (x0, y0, x1, y1), A, np.repeat(Cc[..., None], 3, 2))


def draw_ink(img, cx, cy, R_, shape='star', ink=(30, 26, 30), op=0.9):
    """Ink stamped like the tattoos (0.55 multiply + 0.45 normal)."""
    s = 4; x0, y0, x1, y1 = int(cx - R_ - 4), int(cy - R_ - 4), int(cx + R_ + 4), int(cy + R_ + 4)
    mm = np.zeros(((y1 - y0) * s, (x1 - x0) * s), np.uint8)
    if shape == 'star':
        pts = [[(cx + (R_ if i % 2 == 0 else R_ * 0.45) * np.cos(-np.pi / 2 + i * np.pi / 5) - x0) * s,
                (cy + (R_ if i % 2 == 0 else R_ * 0.45) * np.sin(-np.pi / 2 + i * np.pi / 5) - y0) * s] for i in range(10)]
        cv2.fillPoly(mm, [np.array(pts).astype(np.int32)], 255)
    else:
        cv2.circle(mm, (int((cx - x0) * s), int((cy - y0) * s)), int(R_ * s), 255, -1)
    A = cv2.resize(mm.astype(np.float32) / 255, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) * op
    sub = img[y0:y1, x0:x1].astype(np.float32); inkc = np.array(ink, np.float32)
    col = 0.55 * sub * inkc / 255 + 0.45 * inkc
    return _blend(img, (x0, y0, x1, y1), A, col)


# where a new item is planted -> (x, y) the report must name (within 8 px)
DRAWN = {
    # the verifier's breaks (W1 verify round 1) that v1 missed
    'septum_ring_silver':      (lambda F: draw_ring(F, 935, 420, 4.5), (935, 420)),
    'lip_stud_silver':         (lambda F: draw_stud(F, 955, 455, 3.2), (955, 455)),
    'helix_ring_L_1062_360':   (lambda F: draw_ring(F, 1062, 360, 4.0), (1062, 360)),
    'helix_ring_L_1068_350':   (lambda F: draw_ring(F, 1068, 350, 3.5), (1068, 350)),
    'helix_ring_L_1070_372':   (lambda F: draw_ring(F, 1070, 372, 3.5), (1070, 372)),
    'helix_ring_L_1058_345':   (lambda F: draw_ring(F, 1058, 345, 3.5), (1058, 345)),
    'lip_stud_black':          (lambda F: draw_stud(F, 955, 455, 3.0, 'black'), (955, 455)),
    'ink_star_R_forearm':      (lambda F: draw_ink(F, 520, 1080, 9), (520, 1080)),
    # the historical drift items and the other blind spots
    'two_black_studs_under_lip': (lambda F: draw_stud(draw_stud(F, 940, 452, 2.2, 'black'), 962, 452, 2.2, 'black'), (940, 452)),
    'silver_stud_nose_bridge': (lambda F: draw_stud(F, 945, 372, 2.5), (945, 372)),
    'silver_stud_on_undercut': (lambda F: draw_stud(F, 1072, 320, 2.5), (1072, 320)),
    'grey_ink_dot_belly':      (lambda F: draw_ink(F, 1020, 1120, 4, 'dot', (110, 108, 110), 0.8), (1020, 1120)),
    'blue_black_marker_dot_arm': (lambda F: draw_ink(F, 1330, 1000, 3, 'dot', (40, 48, 80), 0.85), (1330, 1000)),
    'silver_stud_cheek_small': (lambda F: draw_stud(F, 1000, 405, 2.0), (1000, 405)),
}
# known limits (reported, not counted as known-bad): a near-black ring on the near-black undercut changes dE by
# at most ~13 (dE2000 compresses dark differences) and is below the blob gate; it is also near-invisible in the art.
LIMITS = {
    'black_ring_on_black_undercut': (lambda F: draw_ring(F, 1080, 300, 4.0, 2.0, 'black'), (1080, 300)),
}


def benign_probes(F):
    """Benign whole-frame changes (no design change): must raise no flag. Belly cases stay outside the item masks."""
    rf = ref(); R = rf['R']
    known = cv2.dilate(rf['allmask'].astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
    yy, xx = np.mgrid[0:H, 0:W]
    belly = (yy > 950) & (yy < 1180) & (xx > 780) & (xx < 1120) & R.interior & (R.C > 14) & (R.L > 55) & ~known
    f = F.astype(np.float32); out = {}
    bw = cv2.GaussianBlur(belly.astype(np.float32), (0, 0), 3.0)[..., None]        # feathered: a real retouch has a soft edge
    up = cv2.resize(F, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    out['full_lanczos_2x_roundtrip'] = cv2.resize(up, (W, H), interpolation=cv2.INTER_AREA)
    out['levels_plus3'] = np.clip(F.astype(int) + 3, 0, 255).astype(np.uint8)
    out['levels_minus3'] = np.clip(F.astype(int) - 3, 0, 255).astype(np.uint8)
    rng = np.random.default_rng(7)
    out['grain_sigma1p5'] = np.clip(f + rng.normal(0, 1.5, F.shape), 0, 255).round().astype(np.uint8)
    out['lanczos_plus_grain'] = np.clip(out['full_lanczos_2x_roundtrip'] + rng.normal(0, 1.5, F.shape), 0, 255).round().astype(np.uint8)
    ok, buf = cv2.imencode('.jpg', np.ascontiguousarray(F[..., ::-1]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    out['jpeg_q92'] = np.ascontiguousarray(cv2.imdecode(buf, 1)[..., ::-1])
    b = f * (1 + bw * (np.array([1.03, 1.0, 0.985], np.float32) - 1)); out['belly_retint_plus3pct'] = np.clip(b, 0, 255).round().astype(np.uint8)
    b = f * (1 - 0.06 * bw); out['belly_shade_minus6pct'] = np.clip(b, 0, 255).round().astype(np.uint8)
    bl = cv2.GaussianBlur(f, (0, 0), 1.0); out['unsharp_0p5_sigma1'] = np.clip(f + 0.5 * (f - bl), 0, 255).round().astype(np.uint8)
    return out


# whole-frame probes that also run in restore mode (grain adds fine texture and unsharp adds edges by definition, so
# they are paste-mode probes only)
RESTORE_PROBES = ('full_lanczos_2x_roundtrip', 'levels_plus3', 'levels_minus3', 'jpeg_q92', 'belly_retint_plus3pct', 'belly_shade_minus6pct')


def look_zone(F, others):
    """The eye and mouth drawing zones of the other picked-look candidates (E1, MA, the T8 mouth): where they differ
    from the reference by dE > 3 inside the face box, grown 7 px. Used only when checking those other looks."""
    R = ref()['R']; z = np.zeros((H, W), bool)
    for o in others:
        dE = fast_de(Frame(o), R, pre=2.0)
        z |= dE > 3
    fb = np.zeros((H, W), bool); fb[250:520, 820:1100] = True
    return cv2.dilate((z & fb).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0


def synthetic_cases(F):
    rf = ref(); recs = rf['recs']
    def imask(i, grow=2):
        return cv2.dilate(recs[i]['mask'].astype(np.uint8), np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)) > 0
    def remove(img, i):
        m = imask(i, 2)
        return cv2.inpaint(img, m.astype(np.uint8), 4, cv2.INPAINT_TELEA)
    def move(img, i, dx, dy):
        m = imask(i, 1); out = remove(img, i)
        ys, xs = np.nonzero(m); out[ys + dy, xs + dx] = img[ys, xs]
        return out
    cases = {}
    cases['removed_nose_hoop'] = remove(F, 'nose_hoop')
    cases['removed_cuff_R_spike_out'] = remove(F, 'cuff_R_spike_out')
    cases['moved_choker_stud_2px'] = move(F, 'choker_stud', 2, 0)
    cases['moved_navel_bead_3px'] = move(F, 'navel_bead', 0, 3)
    cases['moved_brow_stud_2px_diag'] = move(F, 'brow_stud', 1, 2)
    # mirrored nose hoop: taken off the right nostril, flipped onto the mirror place
    m = imask('nose_hoop', 1); out = remove(F, 'nose_hoop'); ys, xs = np.nonzero(m)
    out[ys, (2 * AX - xs).astype(int)] = F[ys, xs]; cases['mirrored_nose_hoop'] = out
    # recoloured gold: a* +6, b* +34 on the left cuff's upper dome
    out = F.copy(); mm = recs['cuff_L_dome_1']['mask']
    lab = to_lab(F); lab2 = lab.copy(); lab2[..., 1] += 6 * mm; lab2[..., 2] += 34 * mm
    g = np.clip(cv2.cvtColor(np.ascontiguousarray(lab2.astype(np.float32)), cv2.COLOR_LAB2RGB) * 255, 0, 255).round().astype(np.uint8)
    out[mm] = g[mm]; cases['gold_cuff_L_dome_1'] = out
    # shrunk 20%: left ear ball
    out = remove(F, 'ear_ball_L'); d = recs['ear_ball_L']['d']; cx, cy = d['cx'], d['cy']
    mm = imask('ear_ball_L', 1)
    Mx = cv2.getRotationMatrix2D((cx, cy), 0, 0.8)
    wimg = cv2.warpAffine(F, Mx, (W, H), flags=cv2.INTER_AREA); wm = cv2.warpAffine(mm.astype(np.uint8), Mx, (W, H)) > 0
    out[wm] = wimg[wm]; cases['shrunk_ear_ball_L_20pct'] = out
    # extra stud: the brow stud copied onto the belly skin
    out = F.copy(); mm = imask('brow_stud', 1); ys, xs = np.nonzero(mm)
    out[ys + (1062 - 284), xs + (1010 - 1034)] = F[ys, xs]; cases['extra_stud_belly'] = out
    # swoosh sides swapped (each mirrored onto the other hip)
    out = remove(remove(F, 'swoosh_R'), 'swoosh_L')
    for a in ('swoosh_R', 'swoosh_L'):
        mm = imask(a, 1); ys, xs = np.nonzero(mm); out[ys, (2 * AX - xs).astype(int)] = F[ys, xs]
    cases['swooshes_swapped'] = out
    return cases


def soft_cases(F):
    """Fix round 2: every metal item blurred in place (sigma 0.8 and 1.0, the item mask grown 2 px), the way a model
    re-render softens metal while keeping its place and colour; plus one over-sharpened hoop. Each must fail on its own
    item with 'softened' / 'sharpened'."""
    rf = ref(); out = {}
    bl = {sg: cv2.GaussianBlur(F, (0, 0), sg) for sg in (0.8, 1.0)}
    for iid, rec in rf['recs'].items():
        if rec['it']['kind'] != 'metal': continue
        m = cv2.dilate(rec['mask'].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        for sg, B in bl.items():
            c = F.copy(); c[m] = B[m]
            out[f'blur_sigma{sg}_{iid}'] = (c, iid, 'softened')
    f = F.astype(np.float32); us = np.clip(f + 2.0 * (f - cv2.GaussianBlur(f, (0, 0), 1.0)), 0, 255).round().astype(np.uint8)
    m = cv2.dilate(rf['recs']['nose_hoop']['mask'].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    c = F.copy(); c[m] = us[m]; out['unsharp_2p0_nose_hoop'] = (c, 'nose_hoop', 'sharpened')
    return out


def main():
    F = load_rgb(FINAL)
    log = dict(thresholds=dict(EDGE_SOFT=EDGE_SOFT, EDGE_SHARP=EDGE_SHARP, EXTRA=EXTRA, EXTRA_MIN_AREA=EXTRA_MIN_AREA, EXTRA_OUTLINE_MED=EXTRA_OUTLINE_MED, NCC_MIN=NCC_MIN, SHIFT_MAX=SHIFT_MAX, DE_ITEM=DE_ITEM, DE_MEAN=DE_MEAN, SIZE_TOL=SIZE_TOL, RESTORE=RESTORE, EDGE_GRAD_RATIO=EDGE_GRAD_RATIO))
    S = os.path.dirname(CANON)
    clean_set = sorted(glob.glob(os.path.join(S, 'new_body/detail/mouth/final_*.png'))) + [T8_E2, T5]
    others = [load_rgb(p) for p in clean_set if p not in (FINAL, T5)]
    LZ = look_zone(F, others)
    log['look_zone_px'] = int(LZ.sum())
    res_clean = {}
    for p in clean_set:
        # the other looks (E1 eyes, MA mouth, the T8 mouth) differ from the reference by design inside the look
        # zone; the diff scan skips it for them. The reference itself is a self-check, not a benign test.
        r = check(load_rgb(p), look=None if p in (FINAL, T5) else LZ)
        res_clean[os.path.basename(p)] = dict(ok=r['ok'], fails=r['fails'], kind=('self' if p == FINAL else 'not_final' if p == T5 else 'other_look'),
                                              worst=dict(ncc=min(v['ncc'] for v in r['items'].values()),
                                                         shift=max(v['shift_px'] for v in r['items'].values()),
                                                         de_px=max(v['de_px'] for v in r['items'].values()),
                                                         de_mean=max(v['de_mean'] for v in r['items'].values())),
                                              extra_info=r['extra_info'])
        print('clean', os.path.basename(p), r['ok'], r['fails'][:6], res_clean[os.path.basename(p)]['worst'])
    log['clean'] = res_clean
    # benign whole-frame probes: paste mode (item gates + extra scan) and restore mode (design-kept gates)
    log['benign_probes'] = {}
    full = np.ones((H, W), bool)
    for nm, img in benign_probes(F).items():
        r = check(img)
        rr = check(img, base=F, edit_mask=full, mode='restore', items=['brow_stud']) if nm in RESTORE_PROBES else None
        log['benign_probes'][nm] = dict(ok=r['ok'], fails=r['fails'], extra_info=r['extra_info'],
                                        edge=[min(v['edge_ratio'] for v in r['items'].values()), max(v['edge_ratio'] for v in r['items'].values())],
                                        worst=dict(ncc=min(v['ncc'] for v in r['items'].values()), shift=max(v['shift_px'] for v in r['items'].values()),
                                                   de_px=max(v['de_px'] for v in r['items'].values()), de_mean=max(v['de_mean'] for v in r['items'].values())),
                                        restore=None if rr is None else dict(ok=not [f for f in rr['fails'] if f.startswith('restore:')],
                                                                             **{k: v for k, v in rr['restore'].items()}))
        print('benign_probe', nm, r['ok'], r['fails'][:6], r['extra_info'], None if rr is None else rr['restore'])
    # restore-mode cases: model outputs on the 400 crop (final x 800-1200, y 150-550) and Venice trial crops, at 1x
    box400 = (800, 150, 1200, 550)
    def from2x(p, box):
        im = np.array(Image.open(guard(p)).convert('RGB'))
        x0, y0, x1, y1 = box
        return cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    benign, bad, judge_failed = {}, {}, {}
    mdir = os.path.join(S, 'clean/work/models_t400')
    for nm in ('w2x_swin_art_2x', 'w2x_swin_art_noise0_2x'):
        benign[nm] = (_paste(F, from2x(os.path.join(mdir, nm + '.png'), box400), box400), box400)
    x0, y0, x1, y1 = box400
    up = cv2.resize(F[y0:y1, x0:x1], None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    benign['lanczos_2x_roundtrip'] = (_paste(F, cv2.resize(up, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA), box400), box400)
    for nm in ('apisr_rrdb_2x', 'animesharp_4x'):
        bad[nm] = (_paste(F, from2x(os.path.join(mdir, nm + '.png'), box400), box400), box400)
    for nm in ('cugan_pro_conservative_2x', 'cugan_pro_nodenoise_2x', 'w2x_cunet_art_noise0_2x', 'animesharpv4_rcan_2x_fp16'):
        judge_failed[nm] = (_paste(F, from2x(os.path.join(mdir, nm + '.png'), box400), box400), box400)
    plan = json.load(open(guard(os.path.join(S, 'clean/trial_B/inputs/plan.json'))))
    for k, v in plan.items():
        bx = tuple(v['box'])
        p1 = os.path.join(S, 'clean/trial_B', k + '_1x.png')
        im = np.array(Image.open(guard(p1)).convert('RGB'))
        bad['venice_' + k] = (_paste(F, im, bx), bx)
    log['restore'] = {}
    for grp, dd in (('benign', benign), ('bad', bad), ('judge_failed', judge_failed)):
        for nm, (img, bx) in dd.items():
            r = check(img, base=F, edit_mask=_boxmask(bx), mode='restore')
            log['restore'][nm] = dict(group=grp, ok=r['ok'], fails=r['fails'], restore=r.get('restore'))
            print(grp, nm, r['ok'], r['fails'][:8], {k: v for k, v in r.get('restore', {}).items() if k != 'fails'})
    # synthetic breaks (paste mode, base = final, whole frame)
    log['synthetic'] = {}
    for nm, img in synthetic_cases(F).items():
        r = check(img)
        log['synthetic'][nm] = dict(ok=r['ok'], fails=r['fails'])
        print('synthetic', nm, r['ok'], r['fails'][:6])
    # softened / sharpened metal (fix round 2): each must fail on its own item with the named gate
    for nm, (img, iid, want) in soft_cases(F).items():
        r = check(img, items=[iid])
        hit = want in r['items'][iid]['fails']
        log['synthetic'][nm] = dict(ok=not hit, fails=r['fails'], edge_ratio=r['items'][iid]['edge_ratio'], ncc=r['items'][iid]['ncc'],
                                    de_px=r['items'][iid]['de_px'])
        print('soft', nm, 'CAUGHT' if hit else 'MISSED', r['items'][iid]['edge_ratio'], r['fails'][:4])
    # drawn new items: each must be reported as an extra item at the place it was drawn (not just any fail)
    for nm, (fn, (px, py)) in DRAWN.items():
        img = fn(F); r = check(img)
        hit = [e for e in r['extra'] if abs(e['cx'] - px) <= 8 and abs(e['cy'] - py) <= 8]
        log['synthetic']['drawn_' + nm] = dict(ok=not hit, fails=r['fails'], hit=[dict(cx=round(e['cx'], 1), cy=round(e['cy'], 1), via=e['via'], area=e['area']) for e in hit])
        print('drawn', nm, 'CAUGHT' if hit else 'MISSED', [(e['via'], e['area']) for e in hit], r['fails'][:4])
    log['limits'] = {}
    for nm, (fn, (px, py)) in LIMITS.items():
        r = check(fn(F)); hit = [e for e in r['extra'] if abs(e['cx'] - px) <= 8 and abs(e['cy'] - py) <= 8]
        log['limits'][nm] = dict(caught=bool(hit), fails=r['fails'])
        print('limit', nm, 'caught' if hit else 'not caught (known limit)')
    # gates
    other_fa = sum(not v['ok'] for k, v in log['clean'].items() if v['kind'] == 'other_look')
    self_fa = sum(not v['ok'] for k, v in log['clean'].items() if v['kind'] == 'self')
    rest_fa = sum(not v['ok'] for v in log['restore'].values() if v['group'] == 'benign')
    probe_fa = sum(not v['ok'] for v in log['benign_probes'].values()) + sum(not v['restore']['ok'] for v in log['benign_probes'].values() if v['restore'])
    fa = other_fa + self_fa + rest_fa + probe_fa
    caught = sum(not v['ok'] for v in log['restore'].values() if v['group'] == 'bad') + sum(not v['ok'] for v in log['synthetic'].values())
    n_bad = sum(v['group'] == 'bad' for v in log['restore'].values()) + len(log['synthetic'])
    margins = dict(
        diff_near_max_dE=max([v['extra_info'].get('diff_near_max', 0) for v in log['benign_probes'].values()] +
                             [v['extra_info'].get('diff_near_max', 0) for v in log['clean'].values() if v['kind'] != 'not_final']),
        diff_comp_gate=EXTRA['comp_dE_mean'],
        restore_tile_new_edges_max=max([v['restore']['tile_new_edges_max'] for v in log['benign_probes'].values() if v['restore']] +
                                       [v['restore']['tile_new_edges_max'] for v in log['restore'].values() if v['group'] == 'benign']),
        restore_tile_gate=RESTORE['tile_new_edges'],
        restore_new_edge_share_max=max([v['restore']['new_edge_share'] for v in log['benign_probes'].values() if v['restore']] +
                                       [v['restore']['new_edge_share'] for v in log['restore'].values() if v['group'] == 'benign']),
        restore_edge_share_gate=RESTORE['new_edge_share'])
    er = [v2 for grp in (log['benign_probes'],) for v in grp.values() for v2 in v.get('edge', [])]
    margins['edge_ratio_benign'] = [min(er), max(er)] if er else None
    margins['edge_gates'] = [EDGE_SOFT, EDGE_SHARP]
    margins['edge_ratio_soft_cases_max'] = max(v['edge_ratio'] for k, v in log['synthetic'].items() if k.startswith('blur_sigma'))
    log['margins'] = margins
    log['T5_note'] = ('T5 is the pre-T8 base, not a final. Its one flag is real: the T8 belly groove shading also '
                      'darkened the top navel ball in every final (up to 45 levels vs T5; the metal mask of that pass '
                      'missed the ball\'s warm pixels). The metal kit should rebuild that ball.')
    log['summary'] = dict(false_alarms=fa, benign_tests=dict(other_looks=len([1 for v in log['clean'].values() if v['kind'] == 'other_look']),
                                                             face_crop_restores=len(benign), whole_frame_probes=len(log['benign_probes']),
                                                             whole_frame_probes_restore_mode=sum(1 for v in log['benign_probes'].values() if v['restore']),
                                                             self_check=1),
                          note=('the other looks and the self-check share every item pixel with the reference and the diff scan '
                                'skips their own eye/mouth drawing; the real benign tests are the 3 face-crop restores and the '
                                'whole-frame probes'),
                          caught=caught, known_bad=n_bad,
                          soft_metal_cases=sum(1 for k in log['synthetic'] if k.startswith(('blur_sigma', 'unsharp_'))),
                          soft_metal_caught_by_own_gate=sum(1 for k, v in log['synthetic'].items() if k.startswith(('blur_sigma', 'unsharp_')) and not v['ok']),
                          drawn_extra_items=sum(1 for k in log['synthetic'] if k.startswith('drawn_')),
                          drawn_caught_at_place=sum(1 for k, v in log['synthetic'].items() if k.startswith('drawn_') and not v['ok']),
                          judge_failed_flagged=sum(not v['ok'] for v in log['restore'].values() if v['group'] == 'judge_failed'),
                          judge_failed_total=len(judge_failed), margins=margins)
    print(log['summary'])
    save_json(log, FOUND, 'checks', 'a6_checks.json')


if __name__ == '__main__':
    from PIL import Image
    main()
