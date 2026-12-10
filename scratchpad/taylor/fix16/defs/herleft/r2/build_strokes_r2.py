"""Build herleft strokes JSON, FIX ROUND 2 (DECISIONS O, fix16/defs). Coordinates = v14 herleft pixels.

Two layers per kind (the dark one passes the standard gate; the light one carries the two census items that
LIGHTEN pixels, which the darken-only defs layer cannot):
  <kind>_strokes.json        definition lines + soft multiply form shading (defs layer)
  <kind>_light_strokes.json  rim-band continuation along the buttock under-curve (both kinds, identical) and,
                             bare only, the pubic-tuft wisps crossing the mons contour (spec E); rendered with
                             guard false (normal blend), composited AFTER the defs layer (review r1 defect 1)

Round-2 changes (review r1):
 D1  rim band under-curve painted: (968.5,1290.8)->(941,1289), colour (180,151,152), 2.8 px tapering in width
     and opacity to 0 by x941, above the crease and never crossing it (light layer)
 D2  tuft: five sparse wavy cream wisps (#E4D0AA cores, #C4A886 edges on the non-skin side) crossing the mons
     outline by 2.5-5 px between y1046 and y1129, bare only (light layer); no cleft (O2)
 D3  front patellar accent on the lit tendon triangle's lower-front edge (799,1706)->(815,1726)
 D4  collarbone deleted (census: not recommended in profile; it was misplaced)
 D5  one master set: herleft r2 = the master; r2/mirror_for_herright_*.json is its exact mirror (x' = 1663 - x)
 D6  clothed shade clip takes the anti-aliased skin/outline ring (r2/tools/mkclip_r2.py), and the bare clip on
     every pixel where the two bases are identical
 D7  costal arc = ONE spline (681,700)->...->(762,840), thinning to 0.95 px around y760-780 (alpha >= 0.6 of peak),
     one underside tone along it
 D8  knee crease: no elbow; the bend is a smooth curve from y~1662 (min radius printed below, >= 20 px), widths
     taper from y1665 so the bent part is <= 0.8 px and ends at 0.15; tendon tick opacity 0.45, peak 1.1
 D9  rib stroke starts at (681,700), 7-8 px clear of the rim band's inner edge
 D10 rim AA pixels excluded from shading (mkclip_r2: rim blends by blue/red excess over the local skin)
 D11 speck: pass-2 exclusion of change-mask components < 10 px (run_r2.sh), plus clip components < 40 px dropped
 D12 see D6
"""
import json, os, sys
import numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl

H = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herleft'
R2 = H + '/r2'
WARM = [87, 41, 28]          # v14 herleft ab/hip-line core (round 1 measurement)
WARM_FOLD = [89, 41, 27]     # fold crease and patellar accents (round 1, G2-balanced)
SHADE_COL = [204, 178, 162]
SHADE_CLIP = R2 + '/clip/shade_{kind}.png'
LINE_CLIP = R2 + '/clip/line_{kind}.png'
RIM_COL = [180, 151, 152]    # v14's own inner rim band colour at the buttock notch (970,1290)
CREAM = [228, 208, 170]      # spec E tuft core #E4D0AA
CREAM_EDGE = [196, 168, 134] # spec E tuft edge #C4A886
X_MIRROR = 1663


def arc(points, curve='spline'):
    C, s = dl.curve_points(dict(points=points, curve=curve))
    return C, s


def widths_by(points, fn, n=None, curve='spline'):
    """width list at equal arc-length steps; fn(u, y, x) -> width, u = arc fraction."""
    C, s = arc(points, curve)
    L = float(s[-1])
    n = n or max(11, int(L / 3) + 1)
    out = []
    for u in np.linspace(0, 1, n):
        j = int(np.argmin(np.abs(s - u * L)))
        out.append(round(float(fn(u, C[j, 1], C[j, 0], u * L, L)), 3))
    return out


def ease(t, p=0.65):
    return float(np.clip(t, 0, 1)) ** p


def taper(n, peak, a=0.12, b=0.12, peak_at=0.5, rise=0.35, fall=0.35, p=0.65):
    t = np.linspace(0, 1, n)
    w = np.empty(n)
    for i, x in enumerate(t):
        if x < peak_at:
            u = min(1.0, x / max(rise, 1e-6)) if x < rise else 1.0
            w[i] = a + (peak - a) * (u ** p)
        else:
            u = min(1.0, (1 - x) / max(fall, 1e-6)) if (1 - x) < fall else 1.0
            w[i] = b + (peak - b) * (u ** p)
    return [round(float(v), 3) for v in w]


def offset(pts, d):
    P = np.asarray(pts, float)
    tg = np.gradient(P, axis=0)
    tg /= np.hypot(*tg.T)[:, None]
    N = np.stack([-tg[:, 1], tg[:, 0]], 1)
    N *= np.sign(N[:, 1:2] + 1e-9)
    return [[round(float(x), 2), round(float(y), 2)] for x, y in P + d * N]


def min_radius(points, curve='spline', skip=1.0):
    C, s = arc(points, curve)
    keep = (s > skip) & (s < s[-1] - skip)
    d1 = np.gradient(C, s, axis=0)
    d2 = np.gradient(d1, s, axis=0)
    k = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.maximum(np.hypot(*d1.T) ** 3, 1e-9)
    k = k[keep]
    return float(1 / max(k.max(), 1e-9)), C[keep][int(np.argmax(k))].round(1).tolist()


# ---------------- geometry ----------------
RIB_CTRL = [[681.0, 700.0], [691.0, 734.0], [706.0, 764.0], [715.0, 779.0], [741.0, 815.0], [762.0, 840.0]]
# one smooth arc: cubic x(y) least-squares through the review's control points (residual <= 0.14 px), sampled
# every 5 px so the Catmull-Rom spline has no curvature spikes (min radius ~150 px)
_rc = np.polyfit([p[1] for p in RIB_CTRL], [p[0] for p in RIB_CTRL], 3)
RIB = [[round(float(np.polyval(_rc, y)), 2), float(y)] for y in np.arange(700.0, 840.1, 5.0)]


def rib_w(u, y, x, sl, L):
    w = 1.3
    if 752 <= y <= 792:                       # thin waist of the stroke around y760-780 (>= 0.6 of peak alpha)
        w = 1.3 - 0.35 * np.cos(np.clip((y - 772) / 20, -1, 1) * np.pi / 2) ** 2
    if y > 795:
        w = 1.35
    w = min(w, 0.1 + (1.3 - 0.1) * ease(sl / 22.0))          # fade in on open skin
    w = min(w, 0.1 + (1.35 - 0.1) * ease((L - sl) / 20.0))   # fade out at the core-shadow notch
    return w


# knee crease: straight upper part on the v07-v14 wedge centre, then a smooth bend (x grows as (y-1662)^2.5)
def crease_pts():
    ys = list(np.arange(1621.0, 1662.0, 4.0)) + list(np.arange(1662.0, 1692.0, 2.5)) + [1692.2]
    out = []
    for y in ys:
        x = 898.8 + 0.038 * (y - 1621.0)
        if y > 1662.0:
            x += 0.00155 * (y - 1662.0) ** 2.5
        out.append([round(x, 2), y])
    return out


CREASE = crease_pts()


def crease_w(u, y, x, sl, L):
    w = 0.1 + (1.6 - 0.1) * ease(sl / 18.0)
    if y > 1665:
        t = (y - 1665) / (1680 - 1665)
        w = min(w, 1.6 - (1.6 - 0.8) * np.clip(t, 0, 1))
        if y > 1680:
            w = min(w, 0.8 - (0.8 - 0.15) * np.clip((y - 1680) / (1692.2 - 1680), 0, 1))
    return w


TICK = [[919.5, 1683.0], [922.4, 1686.4], [924.9, 1689.8], [927.1, 1693.0], [928.8, 1695.8], [929.8, 1697.6]]
PAT_FRONT = [[799.0, 1706.4], [802.0, 1709.3], [805.0, 1712.6], [808.0, 1716.2], [811.0, 1720.0], [813.4, 1723.2],
             [815.0, 1725.8]]

# mons outline (v14 bare): dark-core left (outer) edge x by y, measured (L < 100)
_OY = [1030, 1040, 1050, 1060, 1070, 1080, 1090, 1100, 1110, 1120, 1130, 1140, 1150]
_OX = [668, 669, 671, 672, 673, 674, 675, 675.5, 676, 678, 680, 682, 684]


def xo(y):
    return float(np.interp(y, _OY, _OX))


def wisp(yc, k, start_in=10.0, rise=18.0, amp=0.35, se=-0.15, ee=-0.9, ey=1.2):
    """one cream wisp: starts on the skin inside the tuft, runs down nearly along the contour, bends outward,
    crosses the outline near yc and ends k px past its outer edge on the background. Quadratic Bezier (start
    tangent dx/dy = -0.15, end tangent dx/dy = -0.9) plus one low S (amp px), sampled densely."""
    y0 = yc - rise
    e = ey * (k + 2.0)
    P0 = np.array([xo(y0) + 1.5 + start_in, y0])
    P2 = np.array([xo(yc + e) - 0.5 - k, yc + e])
    D = P2 - P0
    b = (D[0] - se * D[1]) / (ee - se)
    a = D[1] - b
    assert a > 0 and b > 0, (yc, a, b)
    P1 = P0 + a * np.array([se, 1.0])
    out = []
    for t in np.linspace(0, 1, 13):
        B = (1 - t) ** 2 * P0 + 2 * t * (1 - t) * P1 + t * t * P2
        d = 2 * (1 - t) * (P1 - P0) + 2 * t * (P2 - P1)
        n = np.array([-d[1], d[0]]) / np.hypot(*d)
        B = B + n * amp * np.sin(2 * np.pi * t)
        out.append([round(float(B[0]), 2), round(float(B[1]), 2)])
    return out


WISPS = [wisp(1042, 3.0, start_in=9.0, rise=17, amp=0.3, se=-0.1, ee=-0.8, ey=1.3),
         wisp(1057, 4.5, start_in=11.0, rise=21, amp=-0.35, se=-0.18, ee=-1.0, ey=1.1),
         wisp(1083, 2.5, start_in=8.0, rise=14, amp=0.25, se=-0.12, ee=-0.75, ey=1.4),
         wisp(1101, 5.5, start_in=11.5, rise=22, amp=0.4, se=-0.15, ee=-0.7, ey=1.5),
         wisp(1126, 3.5, start_in=9.5, rise=18, amp=-0.3, se=-0.2, ee=-1.05, ey=1.0),
         wisp(1135, 2.0, start_in=7.0, rise=13, amp=0.2, se=-0.1, ee=-0.85, ey=1.3)]
RIM_BAND = [[968.5, 1290.8], [962.0, 1290.2], [955.0, 1289.6], [948.0, 1289.2], [941.0, 1289.0]]


def items():
    it = []
    L = lambda **k: it.append(dict(dict(type='line', color=WARM, clip=LINE_CLIP), **k))
    S = lambda **k: it.append(dict(dict(type='shade', clip=SHADE_CLIP, color=SHADE_COL), **k))
    # ---------------- torso ----------------
    L(name='costal_margin', curve='spline', points=RIB, widths=widths_by(RIB, rib_w, n=41), opacity=0.5,
      note='census 6 + herright port: ONE costal arc from under the bust front (681,700, 7-8 px clear of the rim '
           'band) to the core-shadow notch (762,840); thins to ~0.95 px around y760-780, never to 0')
    S(name='costal_underside', curve='spline', points=offset(RIB, 2.0)[1:],
      widths=[0.8, 3.5, 4.5, 4.5, 3.0, 0.8], strength=0.12, feather=3.0)
    # ---------------- hip / buttock form ----------------
    S(name='hip_side_form', polygon=[[783, 1000], [738, 1000], [733, 1060], [735, 1130], [728, 1185], [758, 1195],
                                     [768, 1130], [778, 1060]], strength=0.18, feather=11)
    S(name='buttock_form', polygon=[[971, 1035], [983, 1052], [993, 1070], [999, 1090], [1004, 1110], [1009, 1130],
                                    [1013, 1150], [1014, 1175], [1013, 1205], [975, 1205], [977, 1175], [975, 1150],
                                    [971, 1130], [966, 1110], [961, 1090], [957, 1070], [957, 1052], [963, 1035]],
      strength=0.16, feather=13)
    S(name='buttock_under_curve', polygon=[[873, 1258], [903, 1265], [926, 1270], [945, 1275], [958, 1279],
                                           [966, 1282.5], [962, 1284.5], [955, 1284.5], [945, 1284], [934, 1283],
                                           [926, 1281.5], [903, 1277], [873, 1271]],
      strength=0.25, feather=4.0, note='kept off the hand and off the rim band (clip)')
    # ---------------- gluteal fold ----------------
    L(name='glute_fold_crease', curve='spline',
      points=[[968.0, 1297.4], [961.0, 1297.1], [954.0, 1296.4], [947.0, 1295.3],
              [941.0, 1293.9], [935.5, 1292.4], [931.5, 1291.4]],
      widths=[1.75, 1.95, 1.9, 1.75, 1.55, 1.3, 1.05, 0.8, 0.55, 0.32, 0.12],
      opacity=1.0, clip='body', color=WARM_FOLD, note='census 1')
    S(name='glute_fold_shadow_core', curve='spline',
      points=[[965.0, 1300.6], [956.0, 1300.0], [947.0, 1298.6], [939.0, 1296.4], [934.0, 1294.6]],
      widths=[5.5, 5.0, 4.0, 2.6, 0.8], strength=0.42, feather=2.5, note='census 3')
    S(name='glute_fold_shadow_soft', curve='spline',
      points=[[963.0, 1305.0], [952.0, 1303.5], [942.0, 1300.5], [936.0, 1297.5]],
      widths=[11.0, 10.0, 7.0, 2.0], strength=0.13, feather=6)
    # ---------------- thigh ----------------
    S(name='thigh_back_groove', curve='spline',
      points=[[941.0, 1322.0], [938.0, 1360.0], [934.4, 1400.0], [930.0, 1440.0], [925.0, 1480.0], [919.5, 1520.0]],
      widths=[0.6, 3.0, 4.2, 4.2, 3.6, 2.6, 1.4, 0.4], strength=0.2, feather=2.5, note='census 7 (soft tone)')
    IT = [[851.5, 1382.0], [853.4, 1410.0], [855.9, 1445.0], [858.5, 1480.0], [860.3, 1512.0], [861.0, 1534.0],
          [860.8, 1550.0]]
    S(name='thigh_IT_backshade', curve='spline', points=[[x + 6, y] for x, y in IT],
      widths=[0.5, 5, 8, 10, 10, 8, 0.5], strength=0.15, feather=8)
    L(name='thigh_IT_groove', curve='spline', points=IT,
      widths=taper(21, 1.4, a=0.1, b=0.1, peak_at=0.55, rise=0.42, fall=0.3), opacity=0.6)
    L(name='vastus_above_knee', curve='spline',
      points=[[853.5, 1582.0], [846.5, 1592.0], [838.0, 1600.0], [828.5, 1606.0]],
      widths=taper(11, 1.3, a=0.1, b=0.1, peak_at=0.45, rise=0.42, fall=0.42), opacity=0.6)
    # ---------------- knee ----------------
    L(name='knee_back_crease', curve='spline', points=CREASE, widths=widths_by(CREASE, crease_w, n=37),
      opacity=0.9, note='census 4: crisp crease over the v07-v14 wedge; smooth bend from y~1662 (no elbow), '
                        'tapered from y1665 to <= 0.8 px in the bend and 0.15 at the end')
    L(name='knee_back_tendon_tick', curve='spline', points=TICK,
      widths=taper(9, 1.1, a=0.1, b=0.1, peak_at=0.4, rise=0.35, fall=0.45), opacity=0.45,
      note='census 4: secondary accent; ends >= 3 px before the rim band')
    L(name='knee_patellar_back', curve='spline',
      points=[[831.0, 1693.0], [830.0, 1704.0], [828.6, 1716.0], [826.6, 1728.0], [823.4, 1739.0], [819.4, 1749.0]],
      widths=taper(13, 1.45, a=0.1, b=0.1, rise=0.4, fall=0.4), opacity=1.0, color=WARM_FOLD,
      note='census 5: back patellar accent')
    L(name='knee_patellar_front', curve='spline', points=PAT_FRONT,
      widths=taper(11, 1.2, a=0.1, b=0.1, peak_at=0.5, rise=0.42, fall=0.42), opacity=0.62,
      note='census 5 front accent (review r1 D3): on the lower-front edge of the lit tendon triangle, >= 6 px '
           'from the rim band and >= 8 px from the back accent; lighter than the back accent')
    # ---------------- lower leg ----------------
    CALF = [[885.0, 1808.0], [887.6, 1830.0], [889.8, 1855.0], [891.8, 1885.0], [893.0, 1915.0], [893.2, 1945.0],
            [892.4, 1970.0]]
    S(name='calf_groove_backshade', curve='spline',
      points=[[x + 6, y] for x, y in [[885.0, 1808.0], [889.8, 1855.0], [893.0, 1915.0], [892.4, 1970.0]]],
      widths=[0.5, 7, 9, 8, 5, 0.5], strength=0.12, feather=10)
    L(name='calf_lateral_groove', curve='spline', points=CALF,
      widths=taper(21, 1.3, a=0.1, b=0.1, peak_at=0.4, rise=0.38, fall=0.45), opacity=0.55)
    L(name='gastrocnemius_edge', curve='spline',
      points=[[929.5, 1966.5], [936.0, 1969.8], [942.5, 1974.0], [949.0, 1979.2], [954.0, 1983.6], [956.6, 1986.0]],
      widths=taper(11, 1.3, a=0.1, b=0.1, peak_at=0.45, rise=0.4, fall=0.45), opacity=0.6)
    S(name='achilles_hollow', curve='spline',
      points=[[928.0, 2196.0], [929.5, 2218.0], [931.0, 2240.0], [933.0, 2262.0], [935.0, 2282.0]],
      widths=[1.0, 5.0, 7.0, 7.0, 5.5, 3.0, 0.8], strength=0.38, feather=3.5, note='census 8 (low priority)')
    return it


def light_items(kind):
    it = [dict(type='line', name='buttock_undercurve_rimband', curve='spline', points=RIM_BAND,
               widths=[2.8, 2.75, 2.55, 2.25, 1.85, 1.4, 0.95, 0.55, 0.2],
               opacities=[0.85, 0.82, 0.74, 0.6, 0.42, 0.24, 0.1, 0.0],
               color=RIM_COL, guard=False, clip=R2 + '/clip/light_rim_box.png',
               note='census 2 / HL-OPEN-1: v14 inner rim band continued from the notch along the under-curve, '
                    'above the crease; identical in bare and clothed')]
    if kind == 'bare':
        for i, P in enumerate(WISPS):
            n = 9
            it.append(dict(type='line', name=f'tuft_wisp_{i + 1}_edge', curve='spline', points=P,
                           widths=[0.2, 1.1, 1.5, 1.6, 1.6, 1.5, 1.3, 0.9, 0.25], color=CREAM_EDGE, opacity=0.55,
                           guard=False, clip=R2 + '/clip/light_tuft_offskin.png',
                           note='spec E edge colour, only on the outline and background side'))
            it.append(dict(type='line', name=f'tuft_wisp_{i + 1}_core', curve='spline', points=P,
                           widths=[0.15, 0.6, 0.85, 0.9, 0.9, 0.85, 0.75, 0.5, 0.12], color=CREAM, opacity=1.0,
                           guard=False, clip=R2 + '/clip/light_tuft_box.png',
                           note='spec E core: fine cream wisp crossing the mons outline'))
    return it


def build(kind):
    its = []
    for d in items():
        d = dict(d)
        if isinstance(d.get('clip'), str) and '{kind}' in d['clip']:
            d['clip'] = d['clip'].format(kind=kind)
        its.append(d)
    return dict(view=f'herleft_{kind}',
                note='DECISIONS O (fix16/defs/herleft), fix round 2: restored her-left definition lines and form '
                     'shading (darken-only layer). Coordinates in v14 herleft pixels; identical items in bare and '
                     'clothed. Clips: r2/clip/{shade,line}_<kind>.png from r2/tools/mkclip_r2.py (regenerate on the '
                     'v15 merged base). Lighter items are in <kind>_light_strokes.json.',
                items=its)


def build_light(kind):
    return dict(view=f'herleft_{kind}',
                note='fix round 2 LIGHT layer (normal blend, guard false): composite after the defs layer. Rim band '
                     'in both kinds; tuft wisps bare only. Drop the rim item if the outline job paints the same band.',
                items=light_items(kind))


def mirror(d, view):
    out = []
    for it in d['items']:
        it = json.loads(json.dumps(it))
        for k in ('points', 'polygon'):
            if k in it:
                it[k] = [[round(X_MIRROR - x, 2), y] for x, y in it[k]]
        if isinstance(it.get('clip'), str) and it['clip'].startswith(R2):
            it['clip'] = R2 + '/herright_check/clip/' + os.path.basename(it['clip'])
        out.append(it)
    return dict(view=view, note='EXACT mirror of herleft fix-round-2 items (x_hr = 1663 - x_hl), one master set '
                'for both profiles (review r1 D5). Clip masks: herleft/r2/herright_check/clip/ were made with '
                'r2/tools/mkclip_r2.py --view herright from herright v14 (hand mask = herleft hand mask mirrored); '
                'regenerate them on the merged herright base.', items=out)


def main():
    for kind in ('bare', 'clothed'):
        d, l = build(kind), build_light(kind)
        with open(os.path.join(H, f'{kind}_strokes.json'), 'w') as f:
            json.dump(d, f, indent=1)
        with open(os.path.join(H, f'{kind}_light_strokes.json'), 'w') as f:
            json.dump(l, f, indent=1)
        with open(os.path.join(R2, f'mirror_for_herright_{kind}_strokes.json'), 'w') as f:
            json.dump(mirror(d, f'herright_{kind}'), f, indent=1)
        with open(os.path.join(R2, f'mirror_for_herright_{kind}_light_strokes.json'), 'w') as f:
            json.dump(mirror(l, f'herright_{kind}'), f, indent=1)
    print('wrote', len(items()), 'defs items x 2,', len(light_items('bare')), '/', len(light_items('clothed')),
          'light items (bare/clothed), + herright mirrors in r2/')
    for it in items():
        if it['type'] == 'line':
            r, at = min_radius(it['points'])
            print(f"  {it['name']:24s} peak {max(it['widths']):.2f} op {it['opacity']}  min radius {r:6.1f} px at {at}")
    for P in WISPS + [RIM_BAND]:
        r, at = min_radius(P)
        print('  light', P[0], '->', P[-1], f'min radius {r:.1f} at {at}')


if __name__ == '__main__':
    main()
