"""Build the front definition-line strokes JSON (bare and clothed) for fix16/defs (DECISIONS O).
Fix round 1 (the r0 version is kept as build_strokes_r0.py).

All coordinates are v14 front pixels (1696x2528). Existing v14 lines that are overdrawn (hip V, rib
strokes, cleft stub, collar hairlines) are traced on the v14 base itself (ridge.py) so the new stroke
sits exactly on the old one (no doubling).

Round-1 changes (reviewer defects):
- Secondary-weight lines are warm brown ink at opacity 0.9-1.0 (v14's measured browns), not near-black
  ink at low opacity (they read grey). Each fold is drawn as one continuous brown stroke family with
  one width profile per segment instead of stacked 0.5 + 0.8 + 0.36 overlays:
    oblique (brown) -> dark tan section (v14 dark ink, ends AT the tan line) -> pale-zone brown A1
    (contrast ~110) -> pale-zone brown A2 (fades to v14's own V contrast ~80) -> fine point.
  Wherever a new stroke lies over v14's soft V line it is at least as wide as that line (FWHM 2.5 ->
  1.5), so no soft fringe shows beside a narrower crisp core.
- Rib strokes: brown at 0.9, width >= the old line's 1.6-1.7 px over it, darkest in the middle,
  composite core ~L 60-65 (v14 L 65-71), tapering extension of 12 px.
- Outer collarbones: bare only (in clothed they lie under the shirt / on the hair strand); brown,
  faded in from the inner tip, traced onto v14's faint hairline, and passing BEHIND the hair strand
  on the image-left side (protect mask masks/protect_strand_L.png).
- Ankles: both strokes grow out of the outline (junction clip masks), dark at the join, tapering.
- Cleft: runs 2-3 px into the thigh-gap arch outline (junction clip), no light neck.
- Mons: a shaped coverage map (masks/mons_cov_bare.png): sharp lower edge, soft upward, faded ends.
- Clothed hip V (image-left) meets the waistband outline (clip body for the pale-zone stroke).

Usage: python3 build_strokes.py   -> writes ../bare_strokes.json and ../clothed_strokes.json
"""
import json, os, sys, argparse
import numpy as np
from scipy.signal import savgol_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ridge import load_L, darkness, trace  # noqa: E402
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(HERE, '..', '..')), 'tools'))

T = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))  # .../scratchpad/taylor
FRONT = os.path.join(T, 'fix16', 'defs', 'front')
MASKS = os.path.join(FRONT, 'masks')
BASE = {k: os.path.join(T, 'fix14', 'front', f'{k}_v14.png') for k in ('bare', 'clothed')}
CENSUS = json.load(open(os.path.join(FRONT, 'census', 'census_polylines_v14.json')))['features']

INK = [24, 6, 4]          # v14 front dark ink (style.json defaults.front_bare.ink_rgb)
SHADE = [204, 177, 162]   # v14 front tan shade multiply colour (style.json)
# warm secondary browns (v14 front measured cores: rib (109,57,41), thigh (75,37,29); census targets)
BROWN_OBL = [100, 52, 36]     # oblique, on tan (census ~(90,45,30))
BROWN_PALE_A = [114, 66, 46]  # hip V, top of the pale zone (contrast ~110)
BROWN_PALE_B = [128, 82, 62]  # hip V, lower pale zone: fades to v14's own V weight (~80)
BROWN_RIB = [100, 50, 33]     # rib overdraw / extension
BROWN_COL = [96, 52, 36]      # outer collarbones (census ~(90,50,35))


def traced(D, P, y0=None, y1=None, every=4, half=4.0, thr=12.0, win=11):
    """Trace an existing v14 line along polyline P, smooth, keep y0..y1, subsample."""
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


def widths_by(P, fn, n=40, axis=1):
    """Sample a width function of y (axis=1) or x (axis=0) along the Catmull-Rom curve through P at n
    equal arc-length fractions (defline 'widths' are interpolated at equal arc-length fractions)."""
    import deflib as dl
    C, s = dl.curve_points(dict(points=P, curve='spline'))
    u = np.linspace(0, s[-1], n)
    v = np.interp(u, s, C[:, axis])
    return [round(max(0.0, fn(t)), 3) for t in v]


def ramp(xp, fp):
    return lambda v: float(np.interp(v, xp, fp))


def extend(P, n_px, step=4.0):
    """Extend a polyline beyond its last point along the mean direction of its last ~12 px."""
    P = np.asarray(P, float)
    k = max(2, min(len(P), 4))
    d = P[-1] - P[-k]
    d /= np.linalg.norm(d)
    ext = [P[-1] + d * s for s in np.arange(step, n_px + 1e-6, step)]
    return [[round(float(x), 2), round(float(y), 2)] for x, y in np.vstack([P, ext])]


def seg(P, y0, y1):
    return [p for p in P if y0 <= p[1] <= y1]


def build():
    a, L = load_L(BASE['bare'])
    D = darkness(L, 9)
    items = []

    # ---------------------------------------------------------------- abdomen
    # Ab centre line (linea alba): primary dark ink on the v14 midline x=800, over the soft streak.
    # Starts at y 678, just below the chest job's allowed area (ends y 676). Unchanged from r0.
    items.append(dict(type='line', name='ab_centre', curve='spline',
                      points=[[800.0, 678.0], [800.35, 696.0], [800.6, 716.0], [800.45, 736.0],
                              [800.0, 754.0], [799.4, 773.0]],
                      width=dict(start=0.12, peak=2.05, end=0.1, taper_in=16, taper_out=30,
                                 shape='pow', power=0.65),
                      color=INK, opacity=0.95, clip='skin', both=True))

    # Hip V / groin fold + oblique: one continuous fold per side, mirror-symmetric.
    for side in ('L', 'R'):
        V = traced(D, CENSUS[f'hipV_{side}'], every=4)             # v14's own V line, (663,925)->(787,1165)
        sgn = 1 if side == 'L' else -1                              # +1: body centre to the right
        up = [[674.0, 874.0], [671.2, 881.0], [668.6, 888.0], [666.2, 895.0], [664.4, 902.0],
              [663.3, 909.0], [662.9, 915.0], [663.0, 921.0]]
        up = up if side == 'L' else [[round(1600 - x, 2), y] for x, y in up]
        P = up + V
        tanline = 997.0 if side == 'L' else 993.0                   # v14 waist tan line on the fold

        # oblique: warm brown, fades in from 0 at y 874, V-top weight ~1.45 at 925, hands over to the
        # dark tan section inside the V top (fades out by 938 under it)
        Po = seg(P, 870, 941)
        items.append(dict(type='line', name=f'oblique_{side}', curve='spline', points=Po,
                          widths=widths_by(Po, ramp([874, 884, 900, 915, 925, 931, 936, 940],
                                                    [0.08, 0.5, 0.95, 1.25, 1.45, 1.2, 0.5, 0.05]), 28),
                          color=BROWN_OBL, opacity=1.0, clip='skin', both=True))
        # dark tan section: v14 dark ink (as the OG 12798f63 hip V and v14a), peak 2.3, finished AT the
        # tan line (fade over the last ~18 px), so the line is brown from the tan line down
        Pd = seg(P, 918, tanline + 2)
        items.append(dict(type='line', name=f'hipV_{side}_dark', curve='spline', points=Pd,
                          widths=widths_by(Pd, ramp([921, 930, 940, 950, 960, 972, tanline - 17, tanline - 10,
                                                     tanline - 4, tanline],
                                                    [0.08, 1.0, 1.9, 2.25, 2.3, 2.3, 2.15, 1.3, 0.55, 0.06]), 30),
                          color=INK, opacity=0.9, clip='skin', both=True))
        # pale zone A1: warm brown, full width over v14's 2.4-2.5 px soft line (so no soft fringe shows),
        # contrast ~110 at y 1030, narrower (1.9 px) than v14's soft 2.5 px line so the
        # composite keeps v14's weight; grows in under the dark taper, hands over to A2 at ~1085-1108
        Pa = seg(P, tanline - 30, 1110)
        items.append(dict(type='line', name=f'hipV_{side}', curve='spline', points=Pa,
                          widths=widths_by(Pa, ramp([tanline - 28, tanline - 18, tanline - 10, tanline,
                                                     1035, 1060, 1080, 1092, 1100, 1107],
                                                    [0.08, 1.4, 1.85, 1.9, 1.85, 1.75, 1.65, 1.2, 0.6, 0.06]), 40),
                          color=BROWN_PALE_A, opacity=1.0,
                          clip='skin', clip_clothed='body', both=True))
        # pale zone A2: lighter warm brown close to v14's own V weight (contrast ~85 -> ~75), width
        # following the old line's FWHM (2.2 -> 1.5) until it ends at the cleft, then a fine point
        Pb = seg(P, 1080, 1170)
        items.append(dict(type='line', name=f'hipV_{side}_end', curve='spline', points=Pb,
                          widths=widths_by(Pb, ramp([1082, 1092, 1100, 1120, 1135, 1145, 1152, 1157, 1161,
                                                     1163.5, 1165.5],
                                                    [0.08, 1.0, 1.5, 1.45, 1.35, 1.25, 1.15, 1.0, 0.8, 0.5,
                                                     0.08]), 36),
                          color=BROWN_PALE_B, opacity=1.0, clip='skin', bare_only=True))
        # soft multiply shade on the body-centre side of the upper ~60 px of the tan section
        Ps = [[p[0] + sgn * 3.2, p[1]] for p in P if 932 <= p[1] <= 1000]
        items.append(dict(type='shade', name=f'hipV_{side}_shade', curve='spline', points=Ps,
                          widths=[0.5, 4.5, 5.0, 4.5, 0.5], feather=5, strength=0.45,
                          color=SHADE, clip='skin', both=True))

    # Ribcage line under each breast: brown overdraw over the whole v14 stroke (from y 684, width >= the
    # old line's ~1.6-1.7 px, darkest in the middle) plus a 12 px tapering extension down-in.
    for side in ('L', 'R'):
        guide = [[661, 682], [670, 698], [679, 713], [690, 730]] if side == 'L' else \
                [[939, 682], [930, 698], [920, 713], [910, 730]]
        P = traced(D, guide, y0=683.5, y1=713.5, every=3, half=3.0, thr=20.0, win=7)
        P = extend(P, 12.5, step=3.1)
        items.append(dict(type='line', name=f'rib_{side}', curve='spline', points=P,
                          widths=widths_by(P, ramp([684, 687, 691, 695, 709, 713, 717, 721, 724.5],
                                                   [0.1, 0.9, 1.5, 1.75, 1.75, 1.6, 1.15, 0.55, 0.06]), 32),
                          color=BROWN_RIB, opacity=0.9, clip='skin', both=True))

    # ---------------------------------------------------------------- groin (bare only)
    # Vulva cleft (O2): v14a/v13 size and placement, one simple tapered line from y 1137 into the
    # thigh-gap arch outline (core y 1173-1174), overdrawing the v14 stub; junction clip so the last
    # rows (1171-1172) join the arch with no light neck.
    items.append(dict(type='line', name='vulva_cleft', curve='spline',
                      points=[[800.0, 1137.0], [800.05, 1145.0], [800.0, 1152.5], [799.75, 1158.5],
                              [799.1, 1164.5], [798.6, 1169.5], [798.35, 1171.8], [798.25, 1173.5]],
                      widths=[0.1, 0.85, 1.45, 1.78, 1.88, 1.9, 1.92, 1.95, 2.0, 2.1, 2.2, 2.3, 2.3],
                      color=INK, opacity=0.95, clip=os.path.join(MASKS, 'clip_cleft_bare.png'),
                      bare_only=True))
    # Mons contour: two soft multiply arcs (shaped coverage map), no ink.
    items.append(dict(type='shade', name='mons', map=os.path.join(MASKS, 'mons_cov_bare.png'),
                      feather=0.6, strength=0.22, color=SHADE, clip='skin', bare_only=True))

    # ---------------------------------------------------------------- collarbones (outer), bare only
    # E: the collarbones continue out to the shoulders. Brown, traced on v14's faint 1 px hairline.
    # Image-left: v14's inner stroke already reaches the strand (x 664); the outer part starts at the
    # strand's left edge (x 656, behind the hair) with a short taper and fades out by x 614.
    # The path is snapped to v14's hairline rows (row 453 for x 648-656, row 452 for x 629-645) with
    # short transitions where v14 steps, so the thin line does not bead between pixel rows. Peak
    # 0.85 px: composite L >= ~80, lighter than the inner collarbone's tip (L 72-82).
    colL = [[656.0, 453.0], [653.0, 453.0], [649.5, 452.95], [647.5, 452.7], [645.5, 452.25],
            [643.5, 452.03], [640.0, 452.0], [634.0, 452.0], [629.0, 452.0], [625.5, 452.2],
            [621.5, 452.6], [618.0, 452.9], [614.0, 453.0]]
    items.append(dict(type='line', name='collar_outer_L', curve='spline', points=colL,
                      widths=widths_by(colL, ramp([614, 622, 629, 636, 642, 648, 653, 656],
                                                  [0.08, 0.33, 0.55, 0.72, 0.82, 0.85, 0.8, 0.45]), 34, axis=0),
                      color=BROWN_COL, opacity=1.0, clip='skin', bare_only=True))
    # Image-right: fades in over v14's inner tip from 0 at x 927, climbs onto v14's hairline (row 453
    # for x 941-952, row 452 for x 956-970, row 453 again at 975+), full by x 939, fades out by x 986.
    colR = [[927.0, 457.0], [930.0, 456.75], [933.0, 456.3], [935.5, 455.6], [937.5, 454.8],
            [939.5, 454.0], [941.5, 453.4], [943.5, 453.08], [946.0, 453.0], [951.0, 453.0],
            [953.0, 452.9], [955.0, 452.4], [957.0, 452.06], [960.0, 452.0], [970.0, 452.0],
            [972.5, 452.15], [975.0, 452.6], [977.5, 452.92], [981.0, 453.0], [986.0, 453.0]]
    items.append(dict(type='line', name='collar_outer_R', curve='spline', points=colR,
                      widths=widths_by(colR, ramp([927, 931, 935, 939, 945, 952, 958, 966, 975, 986],
                                                  [0.05, 0.3, 0.6, 0.82, 0.85, 0.82, 0.72, 0.55, 0.33, 0.08]),
                                       40, axis=0),
                      color=BROWN_COL, opacity=1.0, clip='skin', bare_only=True))

    # ---------------------------------------------------------------- ankles
    # Outer ankle bones (removed in v13). Both strokes grow out of the outline: dark (~2 px) at the
    # join, tapering to 0 at the inner top end. Junction clip masks let them reach the outline core.
    # Image-left leg: from the outline core (609,2284) across the rim band, up and in (v12's wedge line).
    items.append(dict(type='line', name='ankle_lat_L', curve='spline',
                      points=[[609.0, 2284.4], [613.0, 2281.2], [617.0, 2277.5], [622.0, 2270.6],
                              [627.5, 2264.2], [633.0, 2258.6], [638.5, 2253.4]],
                      widths=[2.1, 2.1, 2.05, 2.0, 1.85, 1.6, 1.25, 0.85, 0.45, 0.08],
                      color=INK, opacity=0.95, clip=os.path.join(MASKS, 'clip_ankL_{kind}.png'), both=True))
    items.append(dict(type='shade', name='ankle_lat_L_shade', curve='spline',
                      points=[[619.0, 2273.0], [622.5, 2266.8], [627.0, 2261.0], [631.5, 2256.2]],
                      widths=[3.0, 4.5, 3.5, 1.8, 0.4], feather=3.0, strength=0.42,
                      color=SHADE, clip='skin', both=True))
    # Image-right leg: from the outline's inner AA edge (999.6,2290), splitting away up and in at
    # ~0.3 px per px (the outline itself drifts in by ~0.06 px per px here) to (984.5,2243).
    items.append(dict(type='line', name='ankle_lat_R', curve='spline',
                      points=[[999.7, 2291.0], [998.6, 2283.0], [996.8, 2274.0], [994.3, 2265.0],
                              [991.3, 2256.5], [988.0, 2249.0], [984.6, 2243.0]],
                      widths=[2.1, 2.1, 2.0, 1.85, 1.6, 1.3, 0.95, 0.6, 0.3, 0.06],
                      color=INK, opacity=0.95, clip=os.path.join(MASKS, 'clip_ankR_{kind}.png'), both=True))
    # soft wedge of shade between the stroke and the outline below the bone (mirror of the left one)
    items.append(dict(type='shade', name='ankle_lat_R_shade', curve='spline',
                      points=[[996.6, 2279.0], [995.0, 2270.0], [992.6, 2262.0], [989.6, 2254.5]],
                      widths=[2.5, 3.6, 3.0, 1.6, 0.4], feather=3.0, strength=0.34,
                      color=SHADE, clip='skin', both=True))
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
        json.dump(dict(view=f'front_{kind}', source='fix16/defs/front/work/build_strokes.py (fix round 1)',
                       note='v14 front pixel coordinates; render with fix16/defs/tools/defline.py '
                            'on fix14/front/%s_v14.png (or the merged v15 base) with --protect '
                            'fix16/chest/measure/allowed_mask.png --protect fix16/defs/front/masks/'
                            'protect_strand_L.png; gate with --allow-ink fix16/defs/front/masks/'
                            'allow_%s.png (see work/render.sh). Clip masks under fix16/defs/front/masks/ '
                            'are v14 figure masks plus junction boxes: rebuild them on the merged base '
                            '(work/make_masks_r1.py) for v15.' % (kind, kind),
                       items=out), f, indent=1)
    return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', default=FRONT)
    a = ap.parse_args()
    items = build()
    for k in ('bare', 'clothed'):
        print(write(items, k, os.path.join(a.outdir, f'{k}_strokes.json')))
