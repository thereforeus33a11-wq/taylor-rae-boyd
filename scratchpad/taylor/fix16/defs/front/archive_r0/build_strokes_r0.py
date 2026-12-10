"""Build the front definition-line strokes JSON (bare and clothed) for fix16/defs (DECISIONS O).

All coordinates are v14 front pixels (1696x2528). Existing v14 lines that are overdrawn (hip V, rib
strokes, cleft stub) are traced on the v14 base itself (ridge.py) so the new stroke sits exactly on the
old one (no doubling). New lines (ab centre, cleft top, ankle bones, outer collarbones) are placed from
the census (fix16/defs/front/census/census_polylines_v14.json), the v14a/v13/v12 references and the OG.

Usage: python3 build_strokes.py [--variant NAME]   -> writes ../bare_strokes.json and ../clothed_strokes.json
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
BASE = {k: os.path.join(T, 'fix14', 'front', f'{k}_v14.png') for k in ('bare', 'clothed')}
CENSUS = json.load(open(os.path.join(FRONT, 'census', 'census_polylines_v14.json')))['features']

INK = [24, 6, 4]          # v14 front dark ink (style.json defaults.front_bare.ink_rgb)
SHADE = [204, 177, 162]   # v14 front tan shade multiply colour (style.json)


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


OBLIQUE = True


def widths_by_y(P, fn, n=40):
    """Sample a width function of y along the Catmull-Rom curve through P at n equal arc-length
    fractions (defline 'widths' are PCHIP-interpolated at equal arc-length fractions)."""
    import deflib as dl
    C, s = dl.curve_points(dict(points=P, curve='spline'))
    u = np.linspace(0, s[-1], n)
    ys = np.interp(u, s, C[:, 1])
    return [round(fn(y), 3) for y in ys]


def extend(P, n_px, step=4.0):
    """Extend a polyline beyond its last point along the mean direction of its last ~12 px."""
    P = np.asarray(P, float)
    k = max(2, min(len(P), 4))
    d = P[-1] - P[-k]
    d /= np.linalg.norm(d)
    ext = [P[-1] + d * s for s in np.arange(step, n_px + 1e-6, step)]
    return [[round(float(x), 2), round(float(y), 2)] for x, y in np.vstack([P, ext])]


def build(variant='main'):
    a, L = load_L(BASE['bare'])
    D = darkness(L, 9)
    items = []

    # ---------------------------------------------------------------- abdomen
    # Ab centre line (linea alba): primary dark ink on the v14 midline x=800, over the soft streak.
    # Starts at y 678, just below the chest job's allowed area (fix16/chest/measure/allowed_mask.png
    # ends at y 676), ends ~40 px above the navel ball (ball top y~812). <=1 px S-curve.
    items.append(dict(type='line', name='ab_centre', curve='spline',
                      points=[[800.0, 678.0], [800.35, 696.0], [800.6, 716.0], [800.45, 736.0],
                              [800.0, 754.0], [799.4, 773.0]],
                      width=dict(start=0.12, peak=2.05, end=0.1, taper_in=16, taper_out=30,
                                 shape='pow', power=0.65),
                      color=INK, opacity=0.95, clip='skin', both=True))

    # Hip V / groin fold, one continuous tapered fold per side, overdrawn on the traced v14 line.
    # base: full length, dark ink at 0.5 (over the old v14 brown line this gives secondary brown,
    # core ~(75,47,37), on the pale zone), lens taper, fine point at the cleft end; dark: same
    # centreline over the tan section (y 925-~1030) at 0.8 (combined alpha 0.9, core ~(42,19,15) as
    # v14a/af7a), same width, fading out across the tan line (y~998): dark on tan, brown on pale.
    for side in ('L', 'R'):
        P = traced(D, CENSUS[f'hipV_{side}'], every=4)
        sgn = 1 if side == 'L' else -1          # +1: body centre is to the right (image-left fold)
        if OBLIQUE:
            # Oblique / iliac line (OG af7a image-left, p3): the fold continues UP from the ASIS corner
            # (v14 V top (663,925)) along the left edge of the v14 flank highlight, so the oblique and
            # the groin fold are one continuous bowed fold (smooth turn at the ASIS, no corner).
            # Kept >= 12 px inside the rim band's inner edge.
            up = [[663.0, 921.0], [662.9, 915.0], [663.3, 909.0], [664.4, 902.0], [666.2, 895.0],
                  [668.6, 888.0], [671.2, 881.0], [674.0, 874.0]]
            up = up if side == 'L' else [[1600 - x, y] for x, y in up]
            P = [[round(x, 2), y] for x, y in up[::-1]] + P
        y0 = P[0][1]
        def w_base(y):
            # fade in over the oblique part, V-top weight ~1.4 at 925, peak 2.3 on tan (950-1000),
            # easing to secondary brown weight through the pale zone, fine point at the cleft end
            return float(np.interp(y, [y0, y0 + 14, 905, 925, 940, 955, 970, 1000, 1015, 1040, 1070,
                                       1100, 1130, 1150, 1160, 1166],
                                   [0.12, 0.6, 1.05, 1.4, 1.9, 2.25, 2.3, 2.3, 2.1, 1.85, 1.6,
                                    1.38, 1.12, 0.8, 0.45, 0.12])) if OBLIQUE else \
                float(np.interp(y, [925, 940, 955, 970, 1000, 1015, 1040, 1070, 1100, 1130, 1150, 1160, 1166],
                                [0.15, 1.5, 2.15, 2.3, 2.3, 2.1, 1.85, 1.6, 1.38, 1.12, 0.8, 0.45, 0.12]))
        items.append(dict(type='line', name=f'hipV_{side}_base', curve='spline', points=P,
                          widths=widths_by_y(P, w_base, 48), color=INK, opacity=0.5, clip='skin',
                          both=True))
        if OBLIQUE:
            # oblique overlay: brings the oblique part to secondary brown (combined alpha ~0.68,
            # core ~(80,50,40) on tan) and fades out inside the V top, where the dark overlay starts
            Po = [p for p in P if p[1] <= 940]
            def w_obl(y):
                return min(w_base(y), float(np.interp(y, [y0, 912, 924, 934, 940], [9, 9, 0.9, 0.2, 0.05])))
            items.append(dict(type='line', name=f'oblique_{side}', curve='spline', points=Po,
                              widths=widths_by_y(Po, w_obl, 24), color=INK, opacity=0.36, clip='skin',
                              both=True))
        Pd = [p for p in P if 925 <= p[1] <= 1032]
        def w_dark(y):
            return float(np.interp(y, [925, 938, 952, 965, 985, 995, 1005, 1015, 1025, 1032],
                                   [0.1, 1.3, 2.05, 2.25, 2.25, 2.0, 1.55, 1.0, 0.45, 0.08]))
        items.append(dict(type='line', name=f'hipV_{side}_dark', curve='spline', points=Pd,
                          widths=widths_by_y(Pd, w_dark, 24), color=INK, opacity=0.8, clip='skin',
                          both=True))
        # soft multiply shade on the body-centre side of the upper ~60 px (af7a)
        Ps = [[p[0] + sgn * 3.2, p[1]] for p in P if 932 <= p[1] <= 1000]
        items.append(dict(type='shade', name=f'hipV_{side}_shade', curve='spline', points=Ps,
                          widths=[0.5, 4.5, 5.0, 4.5, 0.5], feather=5, strength=0.45,
                          color=SHADE, clip='skin', both=True))
        if OBLIQUE:
            # a little soft shade on the flank side of the oblique (the tone edge it sits on)
            Po = [[p[0] - sgn * 3.0, p[1]] for p in P if 880 <= p[1] <= 922]
            items.append(dict(type='shade', name=f'oblique_{side}_shade', curve='spline', points=Po,
                              widths=[0.5, 4.0, 4.5, 3.5, 0.5], feather=5, strength=0.22,
                              color=SHADE, clip='skin', both=True))

    # Ribcage line under each breast: extend the existing v14 stroke ~12 px down-in (toward v12's
    # length). Starts inside the existing stroke at its peak so the join is seamless.
    for side in ('L', 'R'):
        guide = [[661, 682], [670, 698], [679, 713], [690, 730]] if side == 'L' else \
                [[939, 682], [930, 698], [920, 713], [910, 730]]
        P = traced(D, guide, y0=693.5, y1=714.0, every=3, half=3.0, thr=20.0, win=7)
        P = extend(P, 13.0, step=3.25)
        items.append(dict(type='line', name=f'rib_{side}_ext', curve='spline', points=P,
                          widths=[0.3, 1.0, 1.3, 1.42, 1.35, 1.1, 0.75, 0.35, 0.08],
                          color=INK, opacity=0.68, clip='skin', both=True))

    # ---------------------------------------------------------------- groin (bare only)
    # Vulva cleft (O2): v14a/v13 size and placement, one simple tapered line from y 1137 to the
    # thigh-gap arch (apex ~(798,1174)), overdrawing the v14 stub (x 800 -> 798.3).
    items.append(dict(type='line', name='vulva_cleft', curve='spline',
                      points=[[800.0, 1137.0], [800.05, 1145.0], [800.0, 1152.5], [799.75, 1158.5],
                              [799.1, 1164.5], [798.6, 1169.5], [798.3, 1173.2]],
                      widths=[0.1, 0.85, 1.45, 1.78, 1.88, 1.9, 1.92, 1.95, 2.0, 2.1, 2.25],
                      # clip body: the thin arch outline is not in the figure 'body' zone (gate E), so
                      # the line stops at the skin edge (y~1171) and meets the arch through the dark
                      # v14 stub pixels at y 1172 (luma 65/95).
                      color=INK, opacity=0.93, clip='body', bare_only=True))
    # Mons contour: two soft multiply arcs, concave up, meeting just under the cleft top. No ink.
    for side, pts in (('L', [[777.0, 1131.0], [786.0, 1138.6], [796.5, 1141.2]]),
                      ('R', [[823.0, 1131.0], [814.0, 1138.6], [803.5, 1141.2]])):
        items.append(dict(type='shade', name=f'mons_{side}', curve='spline', points=pts,
                          widths=[0.6, 4.5, 6.0, 5.0, 1.0], feather=4.5, strength=0.27,
                          color=SHADE, clip='skin', bare_only=True))

    # ---------------------------------------------------------------- collarbones (outer)
    # E: the collarbones continue out to the shoulders. Secondary brown taper from the tip of the
    # existing inner stroke (668,456) along the faint v14 hairline, fading out by x~614 / 986.
    # Routed under the face-job mask (which covers x>=655-664 at y<=454 on the left).
    colL = [[673.0, 457.4], [667.0, 456.1], [661.0, 455.0], [654.0, 453.9], [646.0, 453.1],
            [637.0, 452.7], [627.0, 452.7], [614.0, 453.3]]
    for side in ('L', 'R'):
        P = colL if side == 'L' else [[round(1600 - x, 2), y] for x, y in colL]
        items.append(dict(type='line', name=f'collar_outer_{side}', curve='spline', points=P,
                          widths=[0.9, 1.25, 1.25, 1.12, 0.95, 0.75, 0.52, 0.28, 0.08],
                          color=INK, opacity=0.72, clip='skin', both=True))

    # ---------------------------------------------------------------- ankles
    # Outer ankle bones (removed in v13). Image-left leg: a tapered stroke growing out of the inner
    # edge of the rim band (skin starts at x 617 there) up and in, plus a soft wedge of shade between
    # it and the rim above (v12). Image-right leg: a thin split stroke inside the outline (v12).
    items.append(dict(type='line', name='ankle_lat_L', curve='spline',
                      points=[[617.0, 2277.5], [622.0, 2270.6], [627.5, 2264.2], [633.0, 2258.6],
                              [638.5, 2253.4]],
                      widths=[1.7, 2.0, 1.95, 1.7, 1.3, 0.8, 0.35, 0.08],
                      color=INK, opacity=0.95, clip='skin', both=True))
    # soft shade hugging the upper (outline) side of the stroke, darkest beside it (v12's wedge,
    # in v14's soft shading style rather than a hard triangle)
    items.append(dict(type='shade', name='ankle_lat_L_shade', curve='spline',
                      points=[[618.5, 2273.0], [622.0, 2266.8], [626.5, 2261.0], [631.0, 2256.2]],
                      widths=[3.0, 4.5, 3.5, 1.8, 0.4], feather=3.0, strength=0.42,
                      color=SHADE, clip='skin', both=True))
    # image-right leg: free-floating lens stroke (both ends tapered) just inside the outline; the
    # outline there is too thin for the 'body' zone, so a stroke "into" it would stop 1 px short.
    items.append(dict(type='line', name='ankle_lat_R', curve='spline',
                      points=[[995.6, 2282.0], [993.6, 2272.5], [991.5, 2263.0], [989.4, 2253.5],
                              [987.2, 2244.5]],
                      widths=[0.35, 1.5, 1.95, 1.85, 1.55, 1.15, 0.75, 0.38, 0.15],
                      color=INK, opacity=0.95, clip='skin', both=True))
    items.append(dict(type='shade', name='ankle_lat_R_shade', curve='spline',
                      points=[[993.0, 2276.0], [990.6, 2265.0], [988.4, 2254.0]],
                      widths=[0.5, 4.0, 3.0, 0.5], feather=4, strength=0.30,
                      color=SHADE, clip='skin', both=True))

    if variant in ('oblique', 'all'):
        # optional: upward extension of each V fold along the flank tone (OG af7a image-left).
        pass
    return items


def write(items, kind, path):
    out = []
    for it in items:
        it = dict(it)
        b, bo = it.pop('both', False), it.pop('bare_only', False)
        if kind == 'clothed' and bo:
            continue
        out.append(it)
    with open(path, 'w') as f:
        json.dump(dict(view=f'front_{kind}', source='fix16/defs/front/work/build_strokes.py',
                       note='v14 front pixel coordinates; render with fix16/defs/tools/defline.py '
                            'on fix14/front/%s_v14.png (or the merged v15 base)' % kind,
                       items=out), f, indent=1)
    return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='main')
    ap.add_argument('--outdir', default=FRONT)
    a = ap.parse_args()
    items = build(a.variant)
    for k in ('bare', 'clothed'):
        print(write(items, k, os.path.join(a.outdir, f'{k}_strokes.json')))
