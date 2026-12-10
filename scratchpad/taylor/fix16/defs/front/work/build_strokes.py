"""Build the front definition-line strokes JSON (bare and clothed) for fix16/defs (DECISIONS O).
Fix round 2 (r1: build_strokes_r1.py, r0: build_strokes_r0.py).

All coordinates are v14 front pixels (1696x2528). Lines that overdraw an existing v14 line (hip V,
rib strokes, cleft stub, collar hairlines) are traced on the v14 base itself so the new stroke sits on
the old one (no doubling).

Round-2 changes (reviewer defects on r1):
- Uses defline's new optional per-arc-length "opacities" and "colors" (tools/defline.py, additive), so
  each feature is ONE stroke whose weight and colour grade along it (no stacked cross-faded items).
- Ab centre line: (800,664)-(799.5,775) (the chest job's final mask_v16chest.png ends at y 630-633 on
  the midline); brown fade-in over ~20 px, dark (v14 ink) only over ~y 690-748, lighter brown tail
  over the last ~30 px.
- Hip V + oblique: ONE spline per side through a least-squares smooth bracket (work/r2/bracket.py):
  the turn from the oblique into v14's V line is spread over y ~895-935 (no vertex; tangent
  continuous). Brown -> dark cross-fade at y 938-962 (15-35 px below the bend), dark -> brown A1
  cross-fade over y 980-1030 (straddling the tan line at 997 / 993), A1 -> A2 over 1085-1110, fine
  point at the cleft. Clothed: clipped to skin + the waistband junction (masks/clip_hipV_clothed.png),
  so the stroke ends inside the black waistband line and never reaches the denim.
- Cleft: 10 px top taper, tip colour graded brown -> v14a's (44,22,18), middle width ~1.65.
- Mons: one continuous soft U tone (masks/mons_cov_bare.png, sigma 4 px both sides).
- Outer collarbones (bare): one smooth sub-pixel spline through v14's hairline centre, 1.05 px,
  constant width, opacity fitted so the composite fades from the inner end (<= ~70 levels) to 0 at x 612 / 988; on the
  right it starts over the inner stroke's tip inside the tan and climbs to the hairline over ~14 px.
- Ankles: image-left stroke 1.6 px peak, ~33 px, sharp point, plus a stronger soft wedge
  (multiply ~0.86/0.79/0.74) filling the triangle between the stroke and the outline above it;
  image-right stroke splits off the outline at y 2280 at ~0.58 px/px for the first 8 px.

Usage: python3 build_strokes.py   -> writes ../bare_strokes.json and ../clothed_strokes.json
"""
import json, os, sys, argparse
import numpy as np
from scipy.signal import savgol_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'r2'))
from ridge import load_L, darkness, trace  # noqa: E402
from bracket import bracket_left  # noqa: E402
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(HERE, '..', '..')), 'tools'))
import deflib as dl  # noqa: E402

T = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))  # .../scratchpad/taylor
FRONT = os.path.join(T, 'fix16', 'defs', 'front')
MASKS = os.path.join(FRONT, 'masks')
BASE = {k: os.path.join(T, 'fix14', 'front', f'{k}_v14.png') for k in ('bare', 'clothed')}
CENSUS = json.load(open(os.path.join(FRONT, 'census', 'census_polylines_v14.json')))['features']
COLOP = json.load(open(os.path.join(HERE, 'r2', 'collar_opacity_smooth.json')))

INK = [24, 6, 4]          # v14 front dark ink (style.json defaults.front_bare.ink_rgb)
SHADE = [204, 177, 162]   # v14 front tan shade multiply colour (style.json)
BROWN_OBL = [100, 52, 36]     # oblique, on tan
BROWN_PALE_A = [114, 66, 46]  # hip V, top of the pale zone
BROWN_PALE_B = [128, 82, 62]  # hip V, lower pale zone
BROWN_RIB = [100, 50, 33]     # rib overdraw / extension
BROWN_COL = [96, 52, 36]      # outer collarbones
BROWN_AB = [90, 45, 30]       # ab centre line: brown ends
CLEFT_INK = [44, 20, 14]      # v14a cleft core (44,22,18), slightly warmer (dE 5.9 to the v14 elbow ink)


def traced(D, P, y0=None, y1=None, every=4, half=4.0, thr=12.0, win=11):
    r = trace(D, P, half, thr=thr)
    ok = r[:, 3] > 0
    xy = r[ok, :2]
    if len(xy) > win:
        xy = np.c_[savgol_filter(xy[:, 0], win, 2), savgol_filter(xy[:, 1], win, 2)]
    if y0 is not None:
        xy = xy[xy[:, 1] >= y0]
    if y1 is not None:
        xy = xy[xy[:, 1] <= y1]
    idx = list(range(0, len(xy), every))
    if idx[-1] != len(xy) - 1:
        idx.append(len(xy) - 1)
    return [[round(float(x), 2), round(float(y), 2)] for x, y in xy[idx]]


def along(P, n=48, axis=1):
    """Coordinate (y if axis=1, x if axis=0) at n equal arc-length fractions of the Catmull-Rom curve
    through P (defline interpolates widths / opacities / colors at equal arc-length fractions)."""
    C, s = dl.curve_points(dict(points=P, curve='spline'))
    u = np.linspace(0, s[-1], n)
    return np.interp(u, s, C[:, axis])


def prof(P, xp, fp, n=48, axis=1, lo=0.0):
    v = along(P, n, axis)
    return [round(max(lo, float(np.interp(t, xp, fp))), 3) for t in v]


def cprof(P, xp, cols, n=48, axis=1):
    v = along(P, n, axis)
    cols = np.asarray(cols, float)
    return [[round(float(np.interp(t, xp, cols[:, k])), 1) for k in range(3)] for t in v]


def extend(P, n_px, step=4.0):
    P = np.asarray(P, float)
    k = max(2, min(len(P), 4))
    d = P[-1] - P[-k]
    d /= np.linalg.norm(d)
    ext = [P[-1] + d * s for s in np.arange(step, n_px + 1e-6, step)]
    return [[round(float(x), 2), round(float(y), 2)] for x, y in np.vstack([P, ext])]


def build():
    a, L = load_L(BASE['bare'])
    D = darkness(L, 9)
    items = []

    # ---------------------------------------------------------------- abdomen
    # Ab centre line (linea alba): one stroke, x drift <= 1 px, (800,664)-(799.5,775).
    P = [[800.0, 664.0], [800.3, 680.0], [800.55, 700.0], [800.6, 720.0], [800.35, 740.0],
         [800.0, 756.0], [799.5, 775.0]]
    items.append(dict(
        type='line', name='ab_centre', curve='spline', points=P,
        widths=prof(P, [664, 670, 676, 684, 690, 696, 740, 747, 754, 761, 767, 772, 775],
                    [0.1, 0.55, 0.95, 1.35, 1.6, 1.85, 1.85, 1.62, 1.35, 1.05, 0.72, 0.38, 0.06], 56),
        opacities=prof(P, [664, 672, 684, 694, 738, 750, 762, 775],
                       [0.55, 0.72, 0.86, 0.92, 0.92, 0.84, 0.72, 0.55], 56),
        colors=cprof(P, [664, 672, 691, 734, 758, 775], [BROWN_AB, BROWN_AB, INK, INK, BROWN_AB, BROWN_AB], 56),
        clip='skin', both=True))

    # Hip V / groin fold + oblique: ONE continuous stroke per side, mirror-symmetric.
    for side in ('L', 'R'):
        VL = traced(D, CENSUS['hipV_L'], every=1)            # v14's own V line (left), every px
        ys, xs, _ = bracket_left(VL, y0=874.0, y1=990.0)
        top = [[float(x), float(y)] for x, y in zip(xs, ys)][::4]
        rest = [p for p in VL if p[1] > 990.5]
        rest = rest[::4] + ([rest[-1]] if (len(rest) - 1) % 4 else [])
        PL = [[round(x, 2), round(y, 2)] for x, y in top] + rest
        P = PL if side == 'L' else [[round(1600.0 - x, 2), y] for x, y in PL]
        sgn = 1 if side == 'L' else -1
        tanline = 997.0 if side == 'L' else 993.0
        n = 120
        items.append(dict(
            type='line', name=f'hipV_{side}', curve='spline', points=P,
            widths=prof(P, [874, 884, 900, 915, 925, 940, 955, 962, 980, 995, 1010, 1030, 1060, 1080,
                            1092, 1100, 1120, 1135, 1145, 1152, 1157, 1161, 1163.5, 1165.5],
                        [0.08, 0.5, 0.95, 1.25, 1.45, 1.75, 2.1, 2.3, 2.3, 2.15, 2.0, 1.9, 1.75, 1.65,
                         1.55, 1.5, 1.45, 1.35, 1.25, 1.15, 1.0, 0.8, 0.5, 0.08], n),
            opacities=prof(P, [874, 938, 962, 980, 1030, 1166], [1.0, 1.0, 0.9, 0.9, 1.0, 1.0], n),
            colors=cprof(P, [874, 938, 962, 980, 1030, 1085, 1110, 1166],
                         [BROWN_OBL, BROWN_OBL, INK, INK, BROWN_PALE_A, BROWN_PALE_A, BROWN_PALE_B,
                          BROWN_PALE_B], n),
            clip='skin', clip_clothed=os.path.join(MASKS, 'clip_hipV_clothed.png'), both=True,
            note=f'tan line at y {tanline}; dark -> brown cross-fade y 980-1030 straddles it'))
        # soft multiply shade on the body-centre side of the upper tan section (af7a-style)
        Ps = [[p[0] + sgn * 3.2, p[1]] for p in P if 936 <= p[1] <= 1000]
        items.append(dict(type='shade', name=f'hipV_{side}_shade', curve='spline', points=Ps,
                          widths=[0.5, 4.5, 5.0, 4.5, 0.5], feather=5, strength=0.45,
                          color=SHADE, clip='skin', both=True))

    # Ribcage line under each breast (unchanged from r1).
    for side in ('L', 'R'):
        guide = [[661, 682], [670, 698], [679, 713], [690, 730]] if side == 'L' else \
                [[939, 682], [930, 698], [920, 713], [910, 730]]
        P = traced(D, guide, y0=683.5, y1=713.5, every=3, half=3.0, thr=20.0, win=7)
        P = extend(P, 12.5, step=3.1)
        items.append(dict(type='line', name=f'rib_{side}', curve='spline', points=P,
                          widths=prof(P, [684, 687, 691, 695, 709, 713, 717, 721, 724.5],
                                      [0.1, 0.9, 1.5, 1.75, 1.75, 1.6, 1.15, 0.55, 0.06], 32),
                          color=BROWN_RIB, opacity=0.9, clip='skin', both=True))

    # ---------------------------------------------------------------- groin (bare only)
    # Vulva cleft (O2): v14a/v13 size and placement, y 1137.5 -> into the thigh-gap arch (1173.5).
    P = [[800.0, 1137.5], [800.05, 1142.0], [800.05, 1147.0], [800.0, 1152.5], [799.75, 1158.5],
         [799.1, 1164.5], [798.6, 1169.5], [798.35, 1171.8], [798.25, 1173.5]]
    items.append(dict(
        type='line', name='vulva_cleft', curve='spline', points=P,
        widths=prof(P, [1137.5, 1139.5, 1142, 1144.5, 1147, 1150, 1156, 1163, 1168, 1170.5, 1172, 1173.5],
                    [0.08, 0.4, 0.8, 1.15, 1.42, 1.58, 1.65, 1.7, 1.8, 2.0, 2.2, 2.3], 40),
        opacities=prof(P, [1137.5, 1142, 1146, 1174], [0.8, 0.9, 0.96, 0.96], 40),
        colors=cprof(P, [1137.5, 1142, 1147, 1174], [[100, 60, 46], [66, 36, 28], CLEFT_INK, CLEFT_INK], 40),
        clip=os.path.join(MASKS, 'clip_cleft_bare.png'), bare_only=True))
    # Mons contour: one continuous soft U tone under the cleft top, no ink.
    items.append(dict(type='shade', name='mons', map=os.path.join(MASKS, 'mons_cov_bare.png'),
                      feather=0.0, strength=0.2, color=SHADE, clip='skin', bare_only=True))

    # ---------------------------------------------------------------- collarbones (outer), bare only
    # Smooth sub-pixel splines through v14's hairline centre (measured: left row 454 at x 654-657,
    # 453 at 646-652, 452 at 630-645, 453 at 622-629; right row 453 at 936-952, 452 at 954-970,
    # 453 at 972-980), constant 1.05 px. The opacity profile (r2/collar_opacity_smooth.json, from
    # r2/fit_collar.py) is fitted so the COMPOSITE (v14's faint hairline + this line) fades steadily
    # outward from the inner end: left ~70 levels at the strand to 0 at x 612; right ~50-60 at the join
    # to 0 at x 988 (v14's own hairline gives 46 at x 937-952 and cannot be lightened); smoothed
    # (sigma 2.5 px) so the line's own weight has no beads.
    colL = [[657.5, 454.2], [652.0, 453.35], [646.0, 452.7], [640.0, 452.3], [634.0, 452.15],
            [628.0, 452.3], [622.0, 452.75], [617.0, 453.2], [611.0, 453.7]]
    items.append(dict(type='line', name='collar_outer_L', curve='spline', points=colL,
                      widths=prof(colL, [611, 614, 657.5], [0.7, 1.05, 1.05], 40, axis=0),
                      opacities=prof(colL, COLOP['L']['x'], COLOP['L']['op'], 96, axis=0),
                      color=BROWN_COL, clip='skin', bare_only=True))
    # Right: starts on v14's inner-stroke tip at the tan line (x 930-935, row 456), climbs to the
    # hairline (row ~453.2 by x 945) with a continuous tangent, then follows its centre. v14's own
    # hairline starts at row 453 at x 936 (3 rows above the inner tip), and it cannot be lightened
    # (gate D), so the climb is kept adjacent to it (no gap = no second row) and light (opacity <= 0.5).
    colR = [[930.5, 456.6], [933.0, 455.55], [936.5, 454.45],
            [940.0, 453.65], [944.0, 453.2], [949.0, 452.95], [953.0, 452.6], [958.0, 452.2],
            [964.0, 452.05], [970.0, 452.25], [976.0, 452.75], [982.0, 453.15], [989.0, 453.5]]
    items.append(dict(type='line', name='collar_outer_R', curve='spline', points=colR,
                      widths=prof(colR, [930.5, 934, 985, 989], [0.6, 1.05, 1.05, 0.7], 48, axis=0),
                      opacities=prof(colR, COLOP['R']['x'], COLOP['R']['op'], 96, axis=0),
                      color=BROWN_COL, clip='skin', bare_only=True))

    # ---------------------------------------------------------------- ankles
    # Image-left outer ankle: from the outline core (609,2284.4) across the rim band, up and in,
    # ~33 px, 1.6 px peak, sharp point. Stronger soft wedge in the triangle above the stroke.
    PaL = [[609.0, 2284.4], [613.0, 2280.2], [617.0, 2276.1], [621.5, 2271.4], [626.0, 2266.7],
           [631.8, 2260.6]]
    items.append(dict(type='line', name='ankle_lat_L', curve='spline', points=PaL,
                      widths=[1.6, 1.6, 1.6, 1.55, 1.45, 1.3, 1.05, 0.75, 0.42, 0.06],
                      color=INK, opacity=0.95, clip=os.path.join(MASKS, 'clip_ankL_{kind}.png'), both=True))
    items.append(dict(type='shade', name='ankle_lat_L_wedge',
                      polygon=[[616.0, 2277.5], [619.5, 2274.4], [624.0, 2269.6], [628.6, 2264.6],
                               [626.5, 2260.5], [621.5, 2258.6], [616.0, 2259.2]],
                      feather=3.5, strength=0.7, color=SHADE, clip='skin', both=True))
    # Image-right outer ankle: splits off the outline at y 2280 at ~0.58 px/px for the first 8 px
    # (gap >= 2 px by y 2272), then up and in at ~0.33 px/px to a sharp point.
    PaR = [[1000.2, 2280.0], [997.9, 2276.0], [995.6, 2272.0], [993.5, 2267.3], [991.6, 2261.6],
           [989.8, 2255.6], [988.1, 2249.8], [986.6, 2245.0]]
    items.append(dict(type='line', name='ankle_lat_R', curve='spline', points=PaR,
                      widths=[1.7, 1.65, 1.6, 1.52, 1.4, 1.22, 1.0, 0.75, 0.45, 0.06],
                      color=INK, opacity=0.95, clip=os.path.join(MASKS, 'clip_ankR_{kind}.png'), both=True))
    items.append(dict(type='shade', name='ankle_lat_R_wedge',
                      polygon=[[996.2, 2272.5], [994.6, 2268.0], [992.8, 2262.5], [991.4, 2257.5],
                               [994.5, 2258.0], [997.4, 2263.0], [998.3, 2268.0]],
                      feather=3.0, strength=0.45, color=SHADE, clip='skin', both=True))
    return items


def write(items, kind, path):
    out = []
    for it in items:
        it = dict(it)
        both, bo = it.pop('both', False), it.pop('bare_only', False)
        cc = it.pop('clip_clothed', None)
        if kind == 'clothed' and bo:
            continue
        if kind == 'clothed' and cc:
            it['clip'] = cc
        if isinstance(it.get('clip'), str):
            it['clip'] = it['clip'].replace('{kind}', kind)
        out.append(it)
    with open(path, 'w') as f:
        json.dump(dict(view=f'front_{kind}', source='fix16/defs/front/work/build_strokes.py (fix round 2)',
                       note='v14 front pixel coordinates; render with fix16/defs/tools/defline.py (needs the '
                            'round-2 per-arc-length "opacities"/"colors" support) on fix14/front/%s_v14.png '
                            '(or the merged v15 base) with --protect fix16/defs/front/masks/protect_strand_L.png '
                            '(the chest protect is fix16/chest/mask_v16chest.png, added automatically); gate '
                            'with --allow-ink fix16/defs/front/masks/allow_%s.png (see work/render.sh). Clip '
                            'masks under fix16/defs/front/masks/ are v14 figure masks plus junction boxes: '
                            'rebuild them on the merged base (work/make_masks_r2.py) for v15.' % (kind, kind),
                       items=out), f, indent=1)
    return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', default=FRONT)
    a = ap.parse_args()
    items = build()
    for k in ('bare', 'clothed'):
        print(write(items, k, os.path.join(a.outdir, f'{k}_strokes.json')))
