"""Build herleft bare/clothed strokes JSON (DECISIONS O, fix16/defs). Coordinates = v14 herleft pixels.
FIX ROUND 1. Same item set, same lines, same place in bare and clothed; clipping keeps them on skin.

Round-1 changes (reviewer defects):
 - D1 pair match: herright's 9 extra items ported here, mirrored (x_hl = 1663 - x_hr), with their own herright
   review defects fixed (IT groove one continuous line without the J hook, calf groove curved, gastrocnemius edge
   tapered off before the rim band, the two costal-margin segments on ONE arc, hip/buttock form shading on both
   kinds, buttock under-curve kept off the hand and off the pale rim-band zone above the crease).
 - D8 warmth: every line uses v14 herleft's own warm interior ink, the ab/hip-line core (87,41,28), instead of the
   near-black outline ink; opacity tuned per role.
 - D4/D10 tick: ends at (930.6,1699.2), well before the knee rim band.
 - D9 knee crease: last 10 px routed along the centre of v14's own tip diagonal (one line, no fork).
 - D5 patellar: depth raised to the 35-40 L range (warm ink, opacity 1.0).
 - D11 fold shadow: shades clip to clip/shade_<kind>.png = skin minus rim-coloured pixels (R-B<35, mean>140, +1 px)
   minus the hand (+4 px), so no shade touches the rim band or the fingers.
"""
import json, os
import numpy as np

OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herleft'
WARM = [87, 41, 28]          # v14 herleft ab/hip-line core (measured, r1/tools/measure_ink.py: (88,42,29) bare)
PALE_INK = [93, 49, 35]      # v14 herleft ink on pale skin (STYLE.md), for the collarbone on the pale shirt-tan skin
WARM_FOLD = [89, 41, 27]     # same ink, 1 dE warmer: balances the fold/patellar warmth against v14 (r1/tools/warm_test.py)
SHADE_CLIP = OUT + '/clip/shade_{kind}.png'
LINE_CLIP = OUT + '/clip/line_{kind}.png'
SHADE_COL = [204, 178, 162]  # explicit: style.json gives herleft_clothed (203,178,162), so shared skin would differ by 1


def taper(n, peak, a=0.12, b=0.12, peak_at=0.5, rise=0.35, fall=0.35, p=0.65):
    """width list along the line: smooth rise from a to peak, plateau, fall to b."""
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


def qbez(P0, P1, P2, ts):
    P0, P1, P2 = map(np.asarray, (P0, P1, P2))
    return [[round(float(v), 2) for v in ((1 - t) ** 2 * P0 + 2 * t * (1 - t) * P1 + t * t * P2)] for t in ts]


def offset(pts, d):
    """offset a polyline by d px along its left-down normal (-ty, tx) (d>0 = toward the lower-left here)."""
    P = np.asarray(pts, float)
    tg = np.gradient(P, axis=0)
    tg /= np.hypot(*tg.T)[:, None]
    N = np.stack([-tg[:, 1], tg[:, 0]], 1)
    N *= np.sign(N[:, 1:2] + 1e-9)          # pick the normal pointing down (+y)
    return [[round(float(x), 2), round(float(y), 2)] for x, y in P + d * N]


# costal margin: ONE quadratic arc from under the bust front (677,690) to the core-shadow notch (762,840),
# drawn as two segments with a gap (upper = herright's ribcage_edge_upper, lower = the rib margin)
RIB = ((677.0, 690.0), (692.5, 763.0), (762.0, 840.0))
RIB_UP = qbez(*RIB, np.linspace(0.0, 0.5, 6))
RIB_LO = qbez(*RIB, np.linspace(0.6, 1.0, 6))


def items():
    it = []
    L = lambda **k: it.append(dict(dict(type='line', color=WARM), **k))
    S = lambda **k: it.append(dict(dict(type='shade', clip=SHADE_CLIP, color=SHADE_COL), **k))
    # ---------------- torso ----------------
    L(name='collarbone', curve='spline', points=[[811.0, 510.0], [797.0, 514.5], [783.0, 518.0], [770.0, 520.0]],
      widths=taper(11, 1.3, a=0.1, b=0.1, peak_at=0.4, rise=0.4, fall=0.4), opacity=0.65, color=PALE_INK,
      note='herright round-1 item (their review D4), mirrored: the clavicle foreshortened at the neck base, below '
           'the head/neck protect (y<473) and the census limit y~495; bare only in effect (the shirt covers it)')
    L(name='ribcage_edge_upper', curve='spline', points=RIB_UP,
      widths=taper(13, 1.35, a=0.1, b=0.1, peak_at=0.45, rise=0.45, fall=0.4), opacity=0.5,
      note='herright port (mirrored), refitted onto the single costal arc; upper segment along the lit rib '
           'plane front boundary')
    S(name='ribcage_upper_underside', curve='spline', points=offset(RIB_UP, 2.0)[1:],
      widths=[0.8, 4.0, 5.0, 4.0, 0.8], strength=0.12, feather=3.0)
    L(name='rib_margin', curve='spline', points=RIB_LO,
      widths=taper(13, 1.35, a=0.1, b=0.1, peak_at=0.6, rise=0.5, fall=0.35), opacity=0.47,
      note='census 6: costal edge, lower segment of the same arc, ends at the core-shadow notch (762,840)')
    S(name='rib_margin_underside', curve='spline', points=offset(RIB_LO, 2.0)[1:-1],
      widths=[0.8, 4.0, 5.0, 3.0, 0.8], strength=0.12, feather=3.0)
    # ---------------- hip / buttock form (both kinds; rule C, same place in clothed where skin shows) ------
    S(name='hip_side_form', polygon=[[783, 1000], [738, 1000], [733, 1060], [735, 1130], [728, 1185], [758, 1195],
                                     [768, 1130], [778, 1060]], strength=0.18, feather=11,
      note='herright port (mirrored)')
    S(name='buttock_form', polygon=[[971, 1035], [983, 1052], [993, 1070], [999, 1090], [1004, 1110], [1009, 1130],
                                    [1013, 1150], [1014, 1175], [1013, 1205], [975, 1205], [977, 1175], [975, 1150],
                                    [971, 1130], [966, 1110], [961, 1090], [957, 1070], [957, 1052], [963, 1035]],
      strength=0.16, feather=13, note='herright port (mirrored)')
    # under-curve shadow of the buttock above the fold: herright port, bottom edge raised so it ends >= 3 px above
    # the pale rim-band zone (941-969, 1287-1293) that the outline job adds; off the hand by the clip
    S(name='buttock_under_curve', polygon=[[873, 1258], [903, 1265], [926, 1270], [945, 1275], [958, 1279],
                                           [966, 1282.5], [962, 1284.5], [955, 1284.5], [945, 1284], [934, 1283],
                                           [926, 1281.5], [903, 1277], [873, 1271]],
      strength=0.25, feather=4.0, note='herright port (mirrored), kept off the hand and the rim-band zone')
    # ---------------- gluteal fold ----------------
    L(name='glute_fold_crease', curve='spline',
      points=[[968.0, 1297.4], [961.0, 1297.1], [954.0, 1296.4], [947.0, 1295.3],
              [941.0, 1293.9], [935.5, 1292.4], [931.5, 1291.4]],
      widths=[1.75, 1.95, 1.9, 1.75, 1.55, 1.3, 1.05, 0.8, 0.55, 0.32, 0.12],
      opacity=1.0, clip='body', color=WARM_FOLD,
      note='census 1: crease from the back-contour notch (968,1297) in to x~932; warm v14 ink')
    S(name='glute_fold_shadow_core', curve='spline',
      points=[[965.0, 1300.6], [956.0, 1300.0], [947.0, 1298.6], [939.0, 1296.4], [934.0, 1294.6]],
      widths=[5.5, 5.0, 4.0, 2.6, 0.8], strength=0.42, feather=2.5, note='census 3')
    S(name='glute_fold_shadow_soft', curve='spline',
      points=[[963.0, 1305.0], [952.0, 1303.5], [942.0, 1300.5], [936.0, 1297.5]],
      widths=[11.0, 10.0, 7.0, 2.0], strength=0.13, feather=6)
    # ---------------- thigh ----------------
    S(name='thigh_back_groove', curve='spline',
      points=[[941.0, 1322.0], [938.0, 1360.0], [934.4, 1400.0], [930.0, 1440.0], [925.0, 1480.0],
              [919.5, 1520.0]],
      widths=[0.6, 3.0, 4.2, 4.2, 3.6, 2.6, 1.4, 0.4], strength=0.2, feather=2.5,
      note='census 7 (low priority): OG 05b4 back-thigh groove, as soft tone (same as herright)')
    S(name='thigh_IT_backshade', curve='spline',
      points=[[x + 6, y] for x, y in [[851.5, 1382.0], [853.4, 1410.0], [855.9, 1445.0], [858.5, 1480.0],
                                      [860.3, 1512.0], [861.0, 1534.0], [860.8, 1550.0]]],
      widths=[0.5, 5, 8, 10, 10, 8, 0.5], strength=0.15, feather=8,
      note='herright round-1 item, mirrored: soft tone on the back side of the groove so it reads as form')
    L(name='thigh_IT_groove', curve='spline',
      points=[[851.5, 1382.0], [853.4, 1410.0], [855.9, 1445.0], [858.5, 1480.0], [860.3, 1512.0],
              [861.0, 1534.0], [860.8, 1550.0]],
      widths=taper(21, 1.4, a=0.1, b=0.1, peak_at=0.55, rise=0.42, fall=0.3), opacity=0.6,
      note='herright thigh_IT_groove_upper + thigh_IT_groove ported as ONE continuous tapered line (no break, no '
           'J): the lateral thigh muscle line (O "thigh muscle lines")')
    L(name='vastus_above_knee', curve='spline',
      points=[[853.5, 1582.0], [846.5, 1592.0], [838.0, 1600.0], [828.5, 1606.0]],
      widths=taper(11, 1.3, a=0.1, b=0.1, peak_at=0.45, rise=0.42, fall=0.42), opacity=0.6,
      note='herright port; starts 32 px below and 7 px in front of the IT-line tip, so the two never read as a J')
    # ---------------- knee ----------------
    L(name='knee_back_crease', curve='spline',
      points=[[898.8, 1621.0], [899.2, 1636.0], [899.7, 1650.0], [900.4, 1663.0], [901.4, 1674.0],
              [902.5, 1682.0], [903.9, 1685.8], [906.0, 1688.4], [907.9, 1690.3], [909.6, 1692.2]],
      widths=taper(17, 1.6, a=0.1, b=0.15, peak_at=0.55, rise=0.45, fall=0.2), opacity=0.9,
      note='census 4: crisp crease over the v07-v14 wedge; its end follows the centre of v14 tip diagonal '
           '(902,1685)->(910,1692) so one line remains')
    L(name='knee_back_tendon_tick', curve='spline',
      points=[[919.5, 1683.0], [922.4, 1686.4], [924.9, 1689.8], [927.1, 1693.0], [928.8, 1695.8],
              [929.8, 1697.6]],
      widths=taper(9, 1.35, a=0.1, b=0.1, peak_at=0.4, rise=0.35, fall=0.45), opacity=0.72,
      note='census 4: tick on the faint v14 tick; tapers to 0 at (929.8,1697.6), >= 3 px before the rim band')
    L(name='knee_patellar_back', curve='spline',
      points=[[831.0, 1693.0], [830.0, 1704.0], [828.6, 1716.0], [826.6, 1728.0],
              [823.4, 1739.0], [819.4, 1749.0]],
      widths=taper(13, 1.45, a=0.1, b=0.1, rise=0.4, fall=0.4), opacity=1.0, color=WARM_FOLD,
      note='census 5: back patellar accent, 35-40 L in the middle third')
    # ---------------- lower leg ----------------
    S(name='calf_groove_backshade', curve='spline',
      points=[[x + 6, y] for x, y in [[885.0, 1808.0], [889.8, 1855.0], [893.0, 1915.0], [892.4, 1970.0]]],
      widths=[0.5, 7, 9, 8, 5, 0.5], strength=0.12, feather=10,
      note='herright round-1 item, mirrored: soft tone on the back side of the calf groove')
    L(name='calf_lateral_groove', curve='spline',
      points=[[885.0, 1808.0], [887.6, 1830.0], [889.8, 1855.0], [891.8, 1885.0], [893.0, 1915.0],
              [893.2, 1945.0], [892.4, 1970.0]],
      widths=taper(21, 1.3, a=0.1, b=0.1, peak_at=0.4, rise=0.38, fall=0.45), opacity=0.55,
      note='herright port, curved with the calf (bows 3-4 px toward the back at mid-calf), tapered both ends')
    L(name='gastrocnemius_edge', curve='spline',
      points=[[929.5, 1966.5], [936.0, 1969.8], [942.5, 1974.0], [949.0, 1979.2], [954.0, 1983.6],
              [956.6, 1986.0]],
      widths=taper(11, 1.3, a=0.1, b=0.1, peak_at=0.45, rise=0.4, fall=0.45), opacity=0.6,
      note='herright port; tapers to 0 at (956.6,1986), >= 4 px before the calf rim band (no blunt clip)')
    S(name='achilles_hollow', curve='spline',
      points=[[928.0, 2196.0], [929.5, 2218.0], [931.0, 2240.0], [933.0, 2262.0], [935.0, 2282.0]],
      widths=[1.0, 5.0, 7.0, 7.0, 5.5, 3.0, 0.8], strength=0.38, feather=3.5,
      note='census 8 (low priority): ratio about (0.94,0.90,0.88)')
    return it


def build(kind):
    its = []
    for d in items():
        d = dict(d)
        if isinstance(d.get('clip'), str) and '{kind}' in d['clip']:
            d['clip'] = d['clip'].format(kind=kind)
        its.append(d)
    return dict(view=f'herleft_{kind}',
                note='DECISIONS O (fix16/defs/herleft), fix round 1: restored her-left definition lines and form '
                     'shading. Coordinates in v14 herleft pixels; identical items in bare and clothed (clip keeps '
                     'them on skin, off the hand and off the rim band). Lines use v14 herleft warm interior ink '
                     '(87,41,28). Re-render on the v15 merged base with defline.py (regenerate the clip masks there '
                     'with r1/tools/mkclip.py).',
                items=its)


def mirror_for_herright(kind):
    """The same set mirrored into herright pixels (x_hr = 1663 - x_hl), clip masks left for herright to supply."""
    d = build(kind)
    out = []
    for it in d['items']:
        it = json.loads(json.dumps(it))
        for k in ('points', 'polygon'):
            if k in it:
                it[k] = [[round(1663 - x, 2), y] for x, y in it[k]]
        if isinstance(it.get('clip'), str) and it['clip'].startswith(OUT):
            it['clip'] = 'HERRIGHT_' + os.path.basename(it['clip']).replace('.png', '').upper() + '_MASK'
        out.append(it)
    return dict(view=f'herright_{kind}', note='Mirror of herleft fix-round-1 items (x_hr = 1663 - x_hl). Replace '
                'HERRIGHT_SHADE_<KIND>_MASK with herright skin minus rim (R-B<35, mean>140, +1 px) minus hand (+4 px).',
                items=out)


def main():
    for kind in ('bare', 'clothed'):
        with open(os.path.join(OUT, f'{kind}_strokes.json'), 'w') as f:
            json.dump(build(kind), f, indent=1)
        with open(os.path.join(OUT, 'r1', f'mirror_for_herright_{kind}_strokes.json'), 'w') as f:
            json.dump(mirror_for_herright(kind), f, indent=1)
    n = len(items())
    print('wrote', n, 'items x 2 (+ herright mirrors in r1/)')
    for it in items():
        if it['type'] == 'line':
            print(f"  {it['name']:24s} peak {max(it['widths']):.2f} op {it['opacity']}")


if __name__ == '__main__':
    main()
