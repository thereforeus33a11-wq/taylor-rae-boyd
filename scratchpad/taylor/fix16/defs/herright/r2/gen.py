"""herright round-2 strokes (source of truth). Writes herright/{bare,clothed}_strokes.json plus the soft shade maps
r2/maps/<target>_<kind>_<item>.png, and (target 'herleft_port') the identical master set mirrored onto her-left
(x_hl = 1663 - x_hr) under herright/port_to_herleft/r2/.

Round-2 changes (review r1):
- costal margin split: upper arch (983,697)-(957,764) main stroke, flank (951,774)-(901,839) lighter, lost-edge gap.
- collarbone 1.8 px at opacity 0.56 (no pixel-phase beading); fold-crease tail at constant >=1.6 px width with an
  opacity fade ("opacities") and a 7 px final taper.
- knee crease end curves down-back along v14's soft V to (753.4,1692.2); tendon tick ends at (733.2,1697.6).
- kneecap upper arc added; calf groove trends back toward the malleolus (133 px, long fades); IT groove and vastus
  line use the her-left geometry so both profiles carry one master set. No Achilles shade on either profile.
- hip_side_form reaches up into the tan flank (fades in from y 945) so it crosses the waist tan line.
- every shade is a 'map' item: its feathered coverage times a SOFT clip (the round-1 shared clip plus a 3 px ring of
  anti-aliased edge pixels weighted by their skin fraction, holes filled), so shading meets the rim, the outlines and
  the shorts' cuff without 1 px stair steps or unshaded slivers. Ink lines keep the round-1 hard clips.
- bare only: five cream tuft wisps past the mons contour, as a multiply map on the non-skin side of the contour
  (never lightens: the black contour stays whole, the wisps show on the background just past it).
Re-run on a merged base before a v15 re-render (maps and clips depend on the base)."""
import sys, os, json, numpy as np
from scipy import ndimage as ndi
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herright'
X = 1663
BROWN = [138, 76, 52]       # v14 herright serratus core
BROWN_DARK = [97, 44, 25]   # v14 herright malleolus core (knee lines, gluteal crease)
BROWN_PALE = [124, 71, 54]  # v14 herright oblique median core (collarbone on pale skin)
SHADE = [204, 178, 162]
CREAM = [228, 208, 170]     # spec E tuft core #E4D0AA (used as a multiply colour)


def prof(pts, curve, pk, pa=0.5, tin=18, tout=18, tip=0.15, sag=0.12, power=0.65):
    C, s = dl.curve_points(dict(points=pts, curve=curve)); L = float(s[-1])
    n = max(41, int(L / 1.5) + 1); ss = np.linspace(0, L, n); u = ss / L
    span = max(pa, 1 - pa); body = pk * (1 - sag * ((u - pa) / span) ** 2)
    tin = min(tin, L * 0.5); tout = min(tout, L * 0.5)
    rise = tip + (pk - tip) * np.clip(ss / max(tin, 1e-6), 0, 1) ** power
    fall = tip + (pk - tip) * np.clip((L - ss) / max(tout, 1e-6), 0, 1) ** power
    return [round(float(v), 3) for v in np.minimum(np.minimum(body, rise), fall)], L


def line(name, pts, pk, color, opacity=1.0, curve='spline', clip='skin', **kw):
    w, L = prof(pts, curve, pk, **kw)
    return dict(type='line', name=name, curve=curve, points=pts, widths=w, clip=clip, opacity=opacity,
                color=color, blend='ink', _len=round(L, 1))


def sub_spline(pts, a, b, n):
    """n points along the Catmull-Rom spline through pts between arc fractions a and b (keeps a cut part collinear)."""
    C, s = dl.curve_points(dict(points=pts, curve='spline'))
    t = np.linspace(a, b, n) * s[-1]
    return [[round(float(np.interp(v, s, C[:, 0])), 2), round(float(np.interp(v, s, C[:, 1])), 2)] for v in t]


def arc_frac_near(pts, q):
    C, s = dl.curve_points(dict(points=pts, curve='spline'))
    j = int(np.argmin(((C - np.asarray(q, float)) ** 2).sum(1)))
    return float(s[j] / s[-1])


def offset(pts, d, side=+1):
    P = np.asarray(pts, float); Tg = np.gradient(P, axis=0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]
    N = np.c_[-Tg[:, 1], Tg[:, 0]]
    return [[round(float(x), 1), round(float(y), 1)] for x, y in P + side * d * N]


# ---------------- geometry (herright pixels) ----------------
COSTAL_R1 = [[983, 697], [975, 722], [965, 750], [950, 778], [932, 806], [915, 826], [901, 839]]
a_up = arc_frac_near(COSTAL_R1, (956.65, 766.55)); a_fl = arc_frac_near(COSTAL_R1, (952.15, 774.35))
COSTAL_UP = sub_spline(COSTAL_R1, 0.0, a_up, 6)
COSTAL_FL = sub_spline(COSTAL_R1, a_fl, 1.0, 6)
IT = [[811.5, 1382.0], [809.6, 1410.0], [807.1, 1445.0], [804.5, 1480.0], [802.7, 1512.0], [802.0, 1534.0], [802.2, 1550.0]]
CALF = [[778.0, 1810.0], [776.3, 1840.0], [774.2, 1872.0], [772.0, 1905.0], [770.2, 1942.0]]
FOLD = [[695.0, 1297.4], [702.0, 1297.1], [709.0, 1296.4], [716.0, 1295.3], [722.0, 1293.9], [727.5, 1292.4], [731.5, 1291.4]]
WISPS = [  # irregular: roots just inside the contour's inner edge, crossing it, 3-6 px past it on the background
    [[990.5, 1032.5], [993.0, 1035.5], [996.0, 1038.6], [999.0, 1040.6]],
    [[989.5, 1042.8], [991.8, 1046.5], [994.3, 1050.2], [997.4, 1052.4]],
    [[987.6, 1055.6], [990.0, 1059.5], [992.3, 1063.6], [994.5, 1068.0]],
    [[986.6, 1066.0], [988.8, 1069.6], [991.6, 1072.8], [995.3, 1074.6]],
    [[986.8, 1074.5], [988.8, 1077.0], [991.0, 1079.2]],
    [[985.3, 1080.2], [987.6, 1084.2], [990.3, 1088.0], [993.7, 1090.6], [996.0, 1091.0]],
    [[985.0, 1094.0], [987.2, 1097.6], [989.2, 1101.4], [990.8, 1105.6]],
    [[983.0, 1107.0], [985.3, 1110.6], [988.0, 1113.8], [991.3, 1115.6]],
]

LINES = [
    line('costal_upper', COSTAL_UP, 1.6, BROWN, 0.95, pa=0.4, tin=16, tout=18, sag=0.1),
    line('costal_flank', COSTAL_FL, 1.6, BROWN, 0.6, pa=0.45, tin=16, tout=20, sag=0.08),
    line('collarbone', [[852, 510], [866, 514.5], [880, 518], [893, 520]], 1.8, BROWN_PALE, 0.56, pa=0.4, tin=13, tout=13, sag=0.1),
    dict(type='line', name='glute_fold_crease', curve='spline', clip='fold', opacity=1.0, color=BROWN_DARK, blend='ink',
         points=FOLD, widths=[1.75, 1.95, 1.9, 1.82, 1.76, 1.72, 1.7, 1.66, 1.5, 0.95, 0.15],
         opacities=[1.0, 1.0, 1.0, 1.0, 0.95, 0.8, 0.68, 0.6, 0.55, 0.52, 0.5]),
    line('thigh_IT_groove', IT, 1.7, BROWN, 0.8, pa=0.68, tin=60, tout=18, sag=0.1),
    line('vastus_above_knee', [[809.5, 1582.0], [816.5, 1592.0], [825.0, 1600.0], [834.5, 1606.0]], 1.7, BROWN, 0.68, pa=0.45, tin=13, tout=14, sag=0.1),
    line('kneecap_upper_arc', [[855.0, 1641.0], [865.0, 1632.5], [879.0, 1627.0]], 1.6, BROWN, 0.55, pa=0.5, tin=10, tout=11, sag=0.1),
    line('knee_back_crease', [[764.2, 1621.0], [763.8, 1636.0], [763.3, 1650.0], [762.6, 1663.0], [761.6, 1674.0], [760.5, 1682.0],
                              [759.1, 1685.8], [757.0, 1688.4], [755.1, 1690.3], [753.4, 1692.2]], 1.6, BROWN_DARK, 0.86,
         pa=0.58, tin=16, tout=16, sag=0.0, tip=0.1),
    dict(type='line', name='knee_back_tendon_tick', curve='spline', clip='skin', opacity=0.75, color=BROWN_DARK, blend='ink',
         points=[[743.5, 1683.0], [740.6, 1686.4], [738.1, 1689.8], [735.9, 1693.0], [734.2, 1695.8], [733.2, 1697.6]],
         widths=[0.1, 0.74, 1.104, 1.35, 1.35, 1.21, 0.953, 0.644, 0.1]),
    dict(type='line', name='knee_patellar_back', curve='spline', clip='skin', opacity=0.87, color=BROWN_DARK, blend='ink',
         points=[[832.0, 1693.0], [833.0, 1704.0], [834.4, 1716.0], [836.4, 1728.0], [839.6, 1739.0], [843.6, 1749.0]],
         widths=[0.1, 0.587, 0.864, 1.095, 1.299, 1.45, 1.45, 1.45, 1.299, 1.095, 0.864, 0.587, 0.1]),
    line('calf_lateral_groove', CALF, 1.6, BROWN, 0.72, pa=0.4, tin=40, tout=45, sag=0.12),
    line('gastrocnemius_edge', [[708, 1987], [720, 1976.5], [733, 1968]], 1.7, BROWN, 0.68, pa=0.4, tin=12, tout=14, sag=0.1),
]

SHADES = [  # geometry in herright pixels; 'clip' names the round-1 hard clip the soft clip grows from
    dict(name='costal_upper_underside', curve='spline', points=offset(COSTAL_UP, 4.5, -1), widths=[0.8, 4.5, 6, 6, 4.5, 0.8],
         strength=0.12, feather=5, clip='nohand'),
    dict(name='costal_flank_underside', curve='spline', points=offset(COSTAL_FL, 4.5, -1), widths=[0.8, 4, 5, 5, 4, 0.8],
         strength=0.1, feather=5, clip='nohand'),
    dict(name='hip_side_form', polygon=[[876, 950], [922, 955], [925, 1000], [930, 1060], [928, 1130], [935, 1185], [905, 1195],
                                        [895, 1130], [885, 1060], [880, 1000]],
         strength=0.17, feather=11, clip='nohand', ramp_y=(945.0, 992.0)),
    dict(name='buttock_form', polygon=[[692, 1035], [680, 1052], [670, 1070], [664, 1090], [659, 1110], [654, 1130], [650, 1150],
                                       [649, 1175], [650, 1205], [688, 1205], [686, 1175], [688, 1150], [692, 1130], [697, 1110],
                                       [702, 1090], [706, 1070], [706, 1052], [700, 1035]], strength=0.16, feather=13, clip='nohand'),
    dict(name='buttock_under_curve', polygon=[[700, 1294], [707, 1293], [718, 1290], [729, 1286.5], [737, 1284], [760, 1279], [790, 1272],
                                              [790, 1258], [760, 1265], [737, 1270], [718, 1275], [705, 1279], [699, 1284]],
         strength=0.25, feather=6, clip='nohand'),
    dict(name='glute_fold_shadow_core', curve='spline', points=[[702.0, 1300.4], [709.0, 1299.8], [716.0, 1298.6], [724.0, 1296.4], [729.0, 1294.6]],
         widths=[2.6, 5.0, 4.0, 2.6, 0.8], strength=0.42, feather=3.0, clip='nohand'),
    dict(name='glute_fold_shadow_soft', curve='spline', points=[[701.0, 1305.0], [711.0, 1303.5], [721.0, 1300.5], [727.0, 1297.5]],
         widths=[8.0, 10.0, 7.0, 2.0], strength=0.13, feather=6, clip='nohand'),
    dict(name='thigh_back_groove', curve='spline', points=[[722.0, 1322.0], [725.0, 1360.0], [728.6, 1400.0], [733.0, 1440.0], [738.0, 1480.0], [743.5, 1520.0]],
         widths=[0.6, 3.0, 4.2, 4.2, 3.6, 2.6, 1.4, 0.4], strength=0.2, feather=2.5, clip='skin'),
    dict(name='thigh_IT_backshade', curve='spline', points=[[x - 6, y] for x, y in IT], widths=[0.5, 5, 8, 10, 10, 8, 0.5],
         strength=0.15, feather=8, clip='skin'),
    dict(name='calf_groove_backshade', curve='spline', points=[[x - 6, y] for x, y in CALF], widths=[0.5, 7, 9, 8, 0.5],
         strength=0.12, feather=10, clip='skin'),
]


# ---------------- masks ----------------
def soft_clip(img, hard, hand_skin, ring=3):
    """hard clip + a ring of edge pixels weighted by skin fraction: w = alpha * L_skin / L_px, alpha from (R-B) chroma
    against the local skin colour (black outline and blue-grey rim have R-B ~ 0). For an anti-aliased pixel between
    skin and the black outline this gives w ~ 1 (multiply leaves the black part black), between skin and the light
    rim w ~ alpha. Holes in the hard clip (single unclassified skin pixels) get w ~ 1. Hand skin never gets shade."""
    a = img.astype(np.float64); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Lp = dl.luma(a); rb = R - B
    hf = hard.astype(np.float64)
    k = np.ones((7, 7))
    den = ndi.convolve(hf, k, mode='constant')
    rb_s = ndi.convolve(rb * hf, k, mode='constant') / np.maximum(den, 1e-6)
    L_s = ndi.convolve(Lp * hf, k, mode='constant') / np.maximum(den, 1e-6)
    alpha = np.clip(rb / np.maximum(rb_s, 1.0), 0, 1)
    w = np.clip(alpha * L_s / np.maximum(Lp, 1.0), 0, 1)
    near = ndi.binary_dilation(hard, iterations=ring) & ~hard & ~hand_skin & (den > 0)
    S = hf.copy()
    S[near] = w[near]
    return S


def shade_cov(it, shape):
    if 'polygon' in it:
        cov = dl.polygon_coverage(it['polygon'], shape, ss=4)
    else:
        C, s = dl.curve_points(it)
        cov, _ = dl.stroke_coverage(C, dl.width_profile(dict(widths=it['widths']), s), shape, ss=4)
    cov = dl.feather(cov.astype(np.float32), float(it.get('feather', 10.0)))
    if 'ramp_y' in it:
        y0, y1 = it['ramp_y']
        yy = np.arange(shape[0], dtype=np.float64)[:, None]
        t = np.clip((yy - y0) / (y1 - y0), 0, 1)
        cov = cov * (t * t * (3 - 2 * t))
    return cov


def save16(path, a):
    Image.fromarray(np.rint(np.clip(a, 0, 1) * 65535).astype(np.uint16)).save(path)


def mirror_pts(pts):
    return [[round(X - x, 2), y] for x, y in pts]


def build(target):
    if target == 'herright':
        view, base_dir, clip_dir, out_dir = 'herright', f'{T}/fix14/herright', f'{H}/clip', H
        mp = lambda p: p
        hand = dl.load_mask(f'{H}/clip/hand_bare.png') | dl.load_mask(f'{H}/clip/hand_clothed.png')
    else:
        view, base_dir, clip_dir, out_dir = 'herleft', f'{T}/fix14/herleft', f'{H}/port_to_herleft/clip', f'{H}/port_to_herleft/r2'
        mp = mirror_pts
        hand = (dl.load_mask(f'{H}/clip/hand_bare.png') | dl.load_mask(f'{H}/clip/hand_clothed.png'))[:, ::-1]
    map_dir = f'{H}/r2/maps'
    os.makedirs(map_dir, exist_ok=True); os.makedirs(out_dir, exist_ok=True)
    for kind in ['bare', 'clothed']:
        img = dl.load_rgb(f'{base_dir}/{kind}_v14.png'); shape = img.shape[:2]
        fm = dl.figure_masks(img)
        hand_skin = ndi.binary_erosion(hand, iterations=3) & fm['skin']  # finger skin; the hand mask's rim (buttock skin between fingertips, outline AA) may take shade
        clips = {c: dl.load_mask(f'{clip_dir}/r1_{c}_{kind}.png') for c in ['skin', 'nohand', 'fold']}
        softs = {}
        items = []
        for it in LINES:
            if target != 'herright' and it['name'] == 'kneecap_upper_arc':
                continue  # her-left: the knee band-aid covers the kneecap; only a stray 10 px stub would show at its edge
            d = {k: v for k, v in it.items() if not k.startswith('_')}
            d['points'] = mp(d['points'])
            d['clip'] = f"{clip_dir}/r1_{it['clip']}_{kind}.png"
            items.append(d)
        for it in SHADES:
            g = dict(it)
            for key in ('points', 'polygon'):
                if key in g: g[key] = mp(g[key])
            if it['clip'] not in softs:
                softs[it['clip']] = soft_clip(img, clips[it['clip']], hand_skin)
            cov = shade_cov(g, shape) * softs[it['clip']]
            mpath = f'{map_dir}/{target}_{kind}_{it["name"]}.png'
            save16(mpath, cov)
            src = {k: g[k] for k in ('points', 'polygon', 'widths', 'curve', 'feather', 'ramp_y') if k in g}
            items.append(dict(type='shade', name=it['name'], map=mpath, feather=0, clip='none', strength=it['strength'],
                              color=SHADE, src=dict(src, clip=f"{clip_dir}/r1_{it['clip']}_{kind}.png",
                                                    soft_clip='hard clip + 3 px skin-fraction ring (r2/gen.py soft_clip)')))
        if kind == 'bare':
            # tuft wisps: multiply map on the non-skin side of the mons contour only (box limits it to the contour)
            box = np.zeros(shape, bool)
            if target == 'herright':
                box[1028:1128, 978:1006] = True
            else:
                box[1028:1128, X - 1005:X - 977] = True
            # only the outer side of the contour: right of (her-left: left of) the darkest column of each row
            Lr = dl.luma(img.astype(np.float64))
            side = np.zeros(shape, bool)
            ys_, xs_ = np.nonzero(box)
            for y in range(ys_.min(), ys_.max() + 1):
                x0_, x1_ = xs_.min(), xs_.max() + 1
                xc = x0_ + int(np.argmin(Lr[y, x0_:x1_]))
                if target == 'herright':
                    side[y, xc + 1:x1_] = True
                else:
                    side[y, x0_:xc] = True
            tclip = (~fm['skin']) & box & side
            cov = np.zeros(shape, np.float32)
            for p in WISPS:
                p = mp(p)
                C, s = dl.curve_points(dict(points=p, curve='spline'))
                w = dl.width_profile(dict(widths=[0.3, 1.0, 1.2, 1.15, 0.9, 0.5, 0.12]), s)
                c, _ = dl.stroke_coverage(C, w, shape, ss=4)
                cov = np.maximum(cov, c)
            cov = cov * tclip
            mpath = f'{map_dir}/{target}_{kind}_tuft_wisps.png'
            save16(mpath, cov)
            items.append(dict(type='shade', name='tuft_wisps_past_contour', map=mpath, feather=0, clip='none', strength=0.9,
                              color=CREAM, src=dict(wisps=[mp(p) for p in WISPS], curve='spline',
                                                    widths=[0.3, 1.0, 1.2, 1.15, 0.9, 0.5, 0.12],
                                                    note='spec E: cream wisps at and slightly past the mons contour (bare). '
                                                         'Multiply on the non-skin side of the contour: never lightens; the black contour stays whole. '
                                                         'v15 merge: do NOT clip this item to the skin mask (re-render the JSON as is).')))
        out = f'{out_dir}/{kind}_strokes.json' if target == 'herright' else f'{out_dir}/{kind}_strokes_mirrored.json'
        json.dump({'view': f'{view}_{kind}', 'note': ('round 2; generated by herright/r2/gen.py' if target == 'herright' else
                   'herright round-2 master set mirrored (x_hl = 1663 - x_hr) by herright/r2/gen.py; maps built on the her-left v14 bases'),
                   'items': items}, open(out, 'w'), indent=1)
        print(target, kind, 'items', len(items), '->', out)


if __name__ == '__main__':
    targets = sys.argv[1:] or ['herright']
    for t in targets:
        build(t)
    for it in LINES:
        print(f"{it['name']:24s} len {it.get('_len', '')!s:6s} peak {max(it['widths']):.2f} op {it.get('opacity')} pts0 {it['points'][0]} ptsN {it['points'][-1]}")
