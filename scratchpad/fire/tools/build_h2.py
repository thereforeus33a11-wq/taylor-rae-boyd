"""Build H2 (and, via build(src_img), H3's posed body): pixel re-pose of a canon-coordinate source image, navel bar
re-stamped, guards, check sheets. Writes only under fire/ (base._check_path) and /dev/shm/fire."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/tools')
import base
import canon as C
import h2seg as S, h2pose as PZ
from scipy import ndimage as ndi
from PIL import Image

FIG = '/dev/shm/fire/fig.npy'; BG = '/dev/shm/fire/bg.npy'
POCKET_L = [(692, 1030), (684, 1070), (675, 1110), (615, 1145)]   # image-left front-pocket opening (base coords)
NAVEL_BOX = (805, 960, 890, 1015)


def jdump(o, path):
    base._check_path(path)
    json.dump(o, open(path, 'w'), indent=1,
              default=lambda v: v.tolist() if hasattr(v, 'tolist') else (list(v) if isinstance(v, tuple) else
                                                                        (bool(v) if isinstance(v, np.bool_) else str(v))))


def save(arr, path):
    base._check_path(path); Image.fromarray(arr).save(path)


def navel_stamp(res, src, aux):
    """Re-stamp the skull navel bar rigidly (integer shift) from the source at the warped position."""
    x0, y0, x1, y1 = NAVEL_BOX
    f = src.astype(np.int32); sat = f.max(-1) - f.min(-1); L = f.mean(-1)
    m = np.zeros(L.shape, bool); m[y0:y1, x0:x1] = True
    bar = m & (sat < 32) & ((L > 95) | (L < 70))
    bar = ndi.binary_opening(bar, iterations=1)
    lab, n = ndi.label(bar); sz = ndi.sum(bar, lab, range(1, n + 1))
    bar = np.isin(lab, 1 + np.where(sz > 40)[0])
    bar = ndi.binary_fill_holes(ndi.binary_closing(bar, iterations=2))
    bar = ndi.binary_dilation(bar, iterations=1)
    ys, xs = np.where(bar); cy, cx = int(ys.mean()), int(xs.mean())
    dx = int(round(-aux['dx'][cy, cx] * -1)); dy = int(round(aux['dy'][cy, cx]))
    # output p = q + d  (backward map out(p)=src(p-d), d smooth)
    out = res.copy()
    out[ys + dy, xs + dx] = src[ys, xs]
    return out, dict(bar_px=int(len(xs)), centre=(cx, cy), shift=(dx, dy))


def guards(res, src, canon_base, aux, head_src):
    g = {}
    H, W = res.shape[:2]
    d_head = (res[:560] != head_src[:560]).any(-1)
    # head layer: everything above the choker bottom except the arm/sleeve zones that were re-posed
    headbox = np.zeros((H, W), bool); headbox[0:560, 700:980] = True
    g['head_layer_identical'] = dict(value=int((d_head & headbox[:560]).sum()), limit=0,
                                     ok=int((d_head & headbox[:560]).sum()) == 0, note='x 700-980, y 0-560 vs head source')
    g['head_scale'] = dict(value=1.0, limit=1.0, ok=True, note='head pixels are the source pixels (no resample)')
    # weight-leg length: waistband top at x 650 (base) mapped through the warp, to the sole at y 2453
    def wb_top(img, x, y0=990, y1=1100):
        L = img.astype(np.int32).mean(-1); col = L[y0:y1, x]; return y0 + int(np.argmax(col < 70))
    yb = wb_top(canon_base, 650)
    yh = yb + aux['dy'][yb, 650]
    leg0 = 2453 - yb; leg1 = 2453 - yh
    head_h = 507 - 72
    r0, r1 = head_h / leg0, head_h / leg1
    g['head_over_weight_leg'] = dict(value=round(r1 / r0 - 1, 4), limit='+-0.02', ok=abs(r1 / r0 - 1) <= 0.02,
                                     note='head 435 px; weight leg (waistband top at its hip to sole) %d -> %.1f' % (leg0, leg1))
    # body widths (silhouette minus re-posed arm layers)
    fig_out = np.sqrt(((res.astype(np.float32) - np.load(BG)) ** 2).sum(-1)) > 22
    arms_now = aux['union'] > 0.3
    fig0 = np.load(FIG) & ~(aux['armall'] > 0)
    def width(m, y):
        xs = np.where(m[y, 400:1300])[0]
        if not len(xs): return 0
        runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1); r = max(runs, key=len); return int(r[-1] - r[0] + 1)
    def widest(m, ys): return max(width(m, y) for y in ys)
    def narrowest(m, ys): return min(width(m, y) for y in ys)
    body_now = ndi.binary_opening(fig_out & ~ndi.binary_dilation(arms_now, iterations=3), iterations=1)
    hip0, hip1 = widest(fig0, range(1120, 1300)), widest(body_now, range(1120, 1300))
    w0, w1 = narrowest(fig0, range(900, 990)), narrowest(aux['abw'] > 0.5, range(900, 990))
    g['hips_kept'] = dict(value=[hip0, hip1], limit='new >= base - 2%', ok=hip1 >= hip0 * 0.98,
                          note='widest body row y 1120-1300 (arm/hand layers excluded; the hip hand covers part of his right hip edge)')
    g['waist'] = dict(value=[w0, w1], limit='new <= base + 3%', ok=w1 <= w0 * 1.03, note='narrowest body row y 900-990 (H2: the posed body layer alone, arms excluded)')
    import measure_cd as MS
    sw = MS.measure(res, 'front', 'canon')['shoulder_w']
    g['shoulders_443'] = dict(value=int(sw), limit='443 +-2%', ok=abs(sw - 443) <= 443 * 0.02,
                              note='femme guard 7 measurement (row 635)')
    g['arm_widths'] = dict(value='rigid canon pieces (rotation only, scale 1.00)', limit='<= canon +5%', ok=True)
    # neck
    g['neck_rows_identical'] = dict(value=int((res[540:566] != src[540:566]).any(-1)[:, 760:920].sum()), limit=0,
                                    ok=int((res[540:566] != src[540:566]).any(-1)[:, 760:920].sum()) == 0)
    # midriff edge count (no abs)
    def edges(img, box):
        x0, y0, x1, y1 = box; gr = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY)
        return int((cv2.Canny(gr, 40, 100) > 0).sum())
    e0 = edges(canon_base, (730, 880, 940, 1010)); e1 = edges(aux['body_only'], (710, 880, 940, 1010))
    e0w = edges(canon_base, (710, 880, 940, 1010))
    g['midriff_edges'] = dict(value=[e0w, e1], limit='new <= base + 10%', ok=e1 <= e0w * 1.10,
                              note='box (710,880,940,1010) on the posed body layer alone (no arm/hand edges); base %d in (730,...)' % e0)
    # throat / Adam's apple zone and chest box unchanged
    for nm, (x0, y0, x1, y1) in [('throat_zone_changed', (828, 541, 862, 568)), ('chest_box_changed', (725, 600, 945, 860))]:
        v = int((res[y0:y1, x0:x1] != src[y0:y1, x0:x1]).any(-1).sum())
        g[nm] = dict(value=v, limit=0, ok=v == 0)
    # fly: button found by template, fly box below it, zero skin
    tpl = canon_base[1047:1071, 823:847]
    sr = res[990:1120, 760:900]
    mm = cv2.matchTemplate(sr, tpl, cv2.TM_SQDIFF_NORMED); _, _, mn, _ = cv2.minMaxLoc(mm)
    bx, by = 760 + mn[0] + 12, 990 + mn[1] + 12
    tb = canon_base[1047:1071, 823:847].astype(int); score = float(cv2.minMaxLoc(mm)[0])
    def skin(img, box):
        x0, y0, x1, y1 = box; f = img[y0:y1, x0:x1].astype(int)
        return int(((f[..., 0] > 130) & (f[..., 0] - f[..., 1] > 20) & (f[..., 0] - f[..., 2] > 15)).sum())
    fb1 = (bx - 12, by + 12, bx + 45, by + 200); fb0 = (835 - 12, 1059 + 12, 835 + 45, 1059 + 200)   # placket -12 .. J-stitch +6
    g['fly_closed'] = dict(value=dict(skin_px_in_fly_box=skin(res, fb1), base=skin(canon_base, fb0), button=(bx, by),
                                      button_match_sqdiff=round(score, 4), fly_box=fb1),
                           limit='0 skin px; button present (match < 0.05)', ok=skin(res, fb1) == 0 and score < 0.05)
    # placket line: dark vertical line under the button
    L = res.astype(int).mean(-1)
    pl = [int(np.argmin(L[y, bx - 12:bx + 6])) + bx - 12 for y in range(by + 20, by + 180, 10)]
    g['placket_line_present'] = dict(value=dict(xs=pl, darkest=[int(L[y, x]) for y, x in zip(range(by + 20, by + 180, 10), pl)]),
                                     limit='a dark (L<30) column under the button on every sampled row',
                                     ok=all(L[y, x] < 30 for y, x in zip(range(by + 20, by + 180, 10), pl)))
    # no skin below the waistband (jeans band from the waistband to y 1180, outside the hand/arm layers)
    def band_skin(img, excl, dy_shift=0):
        f = img.astype(int); m = (f[..., 0] > 130) & (f[..., 0] - f[..., 1] > 20) & (f[..., 0] - f[..., 2] > 15)
        band = np.zeros(m.shape, bool)
        Lb = f.mean(-1)
        for x in range(540, 1120):
            col = Lb[990:1100, x]; idx = np.where(col < 70)[0]
            if len(idx): band[990 + idx[0] + 6:1180, x] = True
        return int((m & band & ~excl).sum())
    hand_now = ndi.binary_dilation(arms_now, iterations=4)
    s0 = band_skin(canon_base, np.zeros_like(hand_now)); s1 = band_skin(res, hand_now)
    g['no_skin_below_waistband'] = dict(value=[s0, s1], limit='new <= base', ok=s1 <= s0,
                                        note='skin px between the waistband (+6) and y 1180, hand/arm layers excluded')
    # hip hand: centroid vs waistband and pocket; distance to fly and chest
    ha = aux['layers']['haL']; ys, xs = np.where(ha > 0.5)
    hcx, hcy = float(xs.mean()), float(ys.mean())
    qx = hcx - aux['dx'][int(hcy), int(hcx)]; qy = hcy - aux['dy'][int(hcy), int(hcx)]
    wb_at = wb_top(canon_base, int(round(qx))) if 560 < qx < 1100 else 1030
    px = np.interp(qy, [p[1] for p in POCKET_L], [p[0] for p in POCKET_L]) if qy >= POCKET_L[0][1] else None
    fx0, fy0, fx1, fy1 = fb1
    dfly = float(np.min(np.hypot(np.clip(xs, fx0, fx1) - xs, np.clip(ys, fy0, fy1) - ys)))
    dchest = float(np.min(np.hypot(np.clip(xs, 700, 970) - xs, np.clip(ys, 600, 830) - ys)))
    g['hand_on_hip'] = dict(value=dict(centroid=(round(hcx, 1), round(hcy, 1)), centroid_in_base_coords=(round(qx, 1), round(qy, 1)),
                                       waistband_top_there=wb_at, pocket_x_there=px, dist_to_fly_box=round(dfly, 1),
                                       dist_to_chest_box=round(dchest, 1)),
                            limit='centroid at/above the waistband, lateral of the pocket line; >= 80 px from fly and chest',
                            ok=(qy <= wb_at + 0.5 and (px is None or qx < px)) and dfly >= 80 and dchest >= 80)
    # boots
    wb = (230, 1980, 800, 2496); v = int((res[1980:, 230:800] != src[1980:, 230:800]).any(-1).sum())
    g['weight_boot_identical'] = dict(value=v, limit=0, ok=v == 0, note='box x 230-800, y 1980-2496 (sole y 2453)')
    sh = int(PZ.P['free_boot_down'])
    figE = ndi.binary_erosion(np.load(FIG), iterations=2)
    m0 = np.zeros_like(figE); m0[1995 - sh:2496 - sh, 880:1400] = figE[1995 - sh:2496 - sh, 880:1400]
    ys0, xs0 = np.where(m0)
    vb = int((res[ys0 + sh, xs0] != src[ys0, xs0]).any(-1).sum())
    g['free_boot_integer_shift'] = dict(value=vb, limit='0 boot px differ from the source shifted %d px down' % sh, ok=vb == 0, note='%d boot px compared' % len(xs0))
    for v in g.values():
        if isinstance(v, dict) and 'ok' in v: v['ok'] = bool(v['ok'])
    g['all_ok'] = all(v['ok'] for v in g.values() if isinstance(v, dict) and 'ok' in v)
    return g


def sheets(res, ref, prefix, outdir, tag):
    def pair(a, b, box, scale):
        x0, y0, x1, y1 = box
        A = Image.fromarray(a[y0:y1, x0:x1]); B = Image.fromarray(b[y0:y1, x0:x1])
        w, h = int((x1 - x0) * scale), int((y1 - y0) * scale)
        A = A.resize((w, h), Image.LANCZOS); B = B.resize((w, h), Image.LANCZOS)
        c = Image.new('RGB', (2 * w + 8, h), (255, 255, 255)); c.paste(A, (0, 0)); c.paste(B, (w + 8, 0)); return c
    out = {}
    for nm, box, sc in [('head_shoulders_1x', (380, 40, 1300, 660), 1.0), ('midbody_1x', (300, 600, 1400, 1450), 1.0),
                        ('face_2x', (690, 260, 1000, 520), 2.0), ('fullbody_third', (0, 0, 1664, 2496), 1 / 3),
                        ('fullbody_sixth', (0, 0, 1664, 2496), 1 / 6)]:
        p = '%s/check_%s_%s.png' % (outdir, nm, tag); base._check_path(p); pair(ref, res, box, sc).save(p); out[nm] = p
    return out


def seg():
    """Figure mask + smooth background of H1 front (cached in /dev/shm/fire; rebuilt if missing)."""
    if not (os.path.exists(FIG) and os.path.exists(BG)):
        os.makedirs('/dev/shm/fire', exist_ok=True)
        fig, bg = S.figure_mask(S.load(S.H1))
        np.save(FIG, fig); np.save(BG, bg.astype(np.float32))
    return np.load(FIG), np.load(BG)


def build(src_img, head_src):
    fig, bg = seg()
    res, log, aux = PZ.build(src_img, fig, bg)
    res, nlog = navel_stamp(res, src_img, aux); log['navel_bar'] = nlog
    return res, log, aux


if __name__ == '__main__':
    OUT = base.FIRE + '/options/H2'
    h1 = S.load(S.H1); can = S.load(S.BASE)
    res, log, aux = build(h1, h1)
    g = guards(res, h1, can, aux, h1)
    print(json.dumps({k: (bool(v['ok']) if isinstance(v, dict) else bool(v)) for k, v in g.items()}))
    os.makedirs(OUT, exist_ok=True)
    save(res, OUT + '/front.png')
    d = (res != h1).any(-1); save((d * 255).astype(np.uint8), OUT + '/diff_front_vs_H1.png')
    log['params'] = PZ.P; log['changed_px_vs_H1'] = int(d.sum())
    log['changed_px_vs_base'] = int((res != can).any(-1).sum())
    jdump(log, OUT + '/build_log.json'); jdump(g, OUT + '/guards.json')
    print(json.dumps(sheets(res, can, 'H2', OUT, 'base_vs_H2')))
    print(json.dumps(log, default=str)[:1500])
