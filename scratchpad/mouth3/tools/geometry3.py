"""Planned geometry for the toothy resting-mouth options R1-R4 (+ R2e smiling-eyes lids), image px on the
1664x2496 base (fly_closed/final/clothed_front.png). Writes mouth3/measure/plan_geometry.json and
mouth3/measure/geometry_overlay_6x.png, prints derived checks. Reuses mouth2/tools/geometry.py conventions:
chord (level line) y = 459.3 - 0.105 (x - 841); v = chord(x) - y (v > 0 = up in his face).
'ul_bot' = lower edge of the upper lip (= the lip line where the lips are closed);
'll_top' = top edge of the lower lip where the lips part (absent = closed there)."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/fly_closed/final/clothed_front.png'
OUT = SCR + '/mouth3/measure'
IPD = 122.0
chord = lambda x: 459.3 - 0.105 * (x - 841.0)
BASE_BITES = {'R': (823.2, 471.8, 2.5), 'L': (856.8, 469.0, 3.0)}   # centre x, y, core radius

G = {
 'R1': dict(name='sly toothy smirk', refs='03, 06, 08', CR=(810, 461.6), CL=(878, 446.5),
   ul_bot=[(810,461.6),(818,461.4),(826,460.8),(834,459.9),(841,458.9),(848,457.6),(855,456.0),(862,454.2),(868,452.2),(873,449.8),(878,446.5)],
   ll_top=[(837,459.4),(844,460.0),(851,460.4),(858,459.6),(864,457.8),(869,455.2),(873.5,451.8),(876.5,448.6),(878,446.5)],
   upper_top=[(810,461.6),(817,458.2),(825,455.0),(833,452.0),(837,451.2),(841,452.0),(845,451.0),(852,450.6),(860,450.0),(867,448.8),(873,447.6),(878,446.5)],
   lower_bot=[(810,461.6),(817,465.0),(825,468.2),(833,470.2),(841,471.0),(849,470.8),(857,469.0),(864,465.6),(870,460.8),(875,453.6),(878,446.5)],
   teeth=dict(kind='clenched', x=(839,875), biteline_frac=0.55, biteline_x=(848,869)),
   canines=[[(865.0,None),(869.0,None),(867.2,'+1.2')]],
   wedges=[(874.5,878)], crease=[(880.0,445.2),(881.4,448.2),(881.0,451.2)],
   bites=None),
 'R2': dict(name='wide knowing smile', refs='01', CR=(804, 457.2), CL=(878, 446.4),
   ul_bot=[(804,457.2),(808,458.8),(813,459.7),(820,459.9),(828,459.5),(835,458.9),(841,458.3),(848,457.6),(855,456.6),(861,455.2),(866,453.5),(871,451.2),(875,448.8),(878,446.4)],
   ll_top=[(804,457.2),(809,460.0),(815,461.8),(822,463.0),(830,463.6),(836,463.7),(841,463.5),(848,463.0),(855,462.0),(861,460.4),(866,458.3),(871,455.2),(875,451.4),(878,446.4)],
   upper_top=[(804,457.2),(810,455.0),(818,452.8),(826,451.2),(834,450.2),(838,450.4),(841,451.2),(844,450.4),(848,450.0),(856,449.9),(864,449.2),(871,448.0),(878,446.4)],
   lower_bot=[(804,457.2),(809,461.8),(816,465.8),(824,468.8),(832,470.6),(841,471.4),(850,471.0),(858,469.2),(865,465.6),(871,459.8),(875,453.6),(878,446.4)],
   teeth=dict(kind='clenched', x=(809,874), biteline_frac=0.55, biteline_x=(818,866)),
   canine_hairlines=[[(823.0,'top'),(821.8,'+2.0')],[(859.0,'top'),(860.4,'+2.0')]],
   wedges=[(804,809),(874,878)], crease=[(880.4,444.8),(881.8,447.8),(881.3,450.8)], crease_R=[(801.8,455.6),(801.2,458.4)],
   bites=None),
 'R3': dict(name='bitchy sneer', refs='09 (+ a touch of 06)', CR=(813, 462.2), CL=(877, 449.0),
   ul_bot=[(813,462.2),(821,461.6),(829,460.8),(837,459.8),(843,459.0),(848,457.4),(853,455.0),(858,453.6),(863,453.2),(867,453.4),(871,452.6),(874,451.2),(877,449.0)],
   ll_top=[(843,459.0),(849,458.6),(855,458.0),(861,457.4),(866,456.6),(870,455.2),(873.5,452.8),(877,449.0)],
   upper_top=[(813,462.2),(820,458.6),(828,455.2),(835,452.4),(841,452.4),(846,450.8),(852,449.4),(858,447.6),(863,447.0),(868,447.4),(873,448.0),(877,449.0)],
   lower_bot=[(813,462.2),(820,465.6),(828,468.4),(836,469.8),(843,470.0),(850,469.2),(857,467.4),(863,464.6),(868,461.0),(872,456.6),(875,452.6),(877,449.0)],
   teeth=dict(kind='upper', x=(846,874)),
   canines=[[(862.0,None),(866.0,None),(864.2,'+0.8')]],
   pinch=(813,816), crease=[(878.6,448.0),(879.6,451.0)], sneer_mark=[(866.0,445.2),(867.0,447.6)],
   bites=None),
 'R4': dict(name='taunting grin', refs='05, 02 (toned down)', CR=(806, 459.5), CL=(876, 448.1),
   ul_bot=[(806,459.5),(811,460.6),(818,461.0),(826,460.6),(834,459.6),(841,458.9),(848,458.2),(855,457.2),(861,455.8),(866,454.0),(870,452.0),(873,450.2),(876,448.1)],
   ll_top=[(806,459.5),(810,461.4),(816,463.4),(823,464.8),(831,465.5),(838,465.7),(844,465.6),(851,465.0),(858,463.0),(864,461.0),(869,458.4),(873,454.4),(876,448.1)],
   teeth_bot=[(812,461.6),(818,463.0),(826,463.7),(834,463.0),(841,462.3),(848,461.6),(855,460.6),(861,459.2),(866,457.6),(871,454.8)],
   upper_top=[(806,459.5),(812,456.6),(820,454.0),(828,451.8),(835,450.6),(841,451.4),(847,450.4),(855,450.2),(862,449.6),(868,448.8),(872,448.4),(876,448.1)],
   lower_bot=[(806,459.5),(810,464.0),(816,467.8),(824,470.6),(832,472.4),(841,473.0),(850,472.6),(858,470.6),(865,466.4),(870,461.0),(874,454.6),(876,448.1)],
   teeth=dict(kind='upper+interior', x=(812,871)),
   canines=[[(822.0,None),(825.4,None),(823.6,'+1.4')],[(858.6,None),(862.0,None),(860.2,'+1.4')]],
   crease=[(878.2,446.8),(879.6,449.8),(879.2,452.8)], crease_R=[(803.6,457.8),(803.0,460.6)],
   bites=None),
}
LIDS = dict(
  R_now=[(742,386),(750,393),(758,395),(766,396),(774,394),(782,392),(790,389.5),(798,387)],
  L_now=[(874,378.5),(886,378.5),(898,380),(906,380),(914,378.5),(922,374.5),(926,371)],
  lift_R=2.0, lift_L=2.5)

def interp(pts, x):
    xs, ys = zip(*pts); return float(np.interp(x, xs, ys))
def ll(g, x):
    if 'll_top' in g and g['ll_top'][0][0] <= x <= g['ll_top'][-1][0]: return interp(g['ll_top'], x)
    return interp(g['ul_bot'], x)

def bite_gap(g, bx, by, r):
    cen = (by - r) - interp(g['lower_bot'], bx)
    mn = min((by - np.sqrt(max(r*r - dx*dx, 0))) - interp(g['lower_bot'], bx + dx) for dx in np.linspace(-r, r, 21))
    return round(float(cen), 2), round(float(mn), 2)

def place_bites(g):
    res = {}
    for s, (ox, oy, r) in BASE_BITES.items():
        cx = g['CR'][0] if s == 'R' else g['CL'][0]
        best = None
        for mx in range(-20, 21):
            for my in range(-6, 5):
                bx, by = ox + mx, oy + my
                inside = (bx - cx) if s == 'R' else (cx - bx)
                vb = by - chord(bx)
                if not (3.5 <= inside <= 8.5 and 9.0 <= vb <= 12.0): continue
                cen, mn = bite_gap(g, bx, by, r)
                if cen < 3.5 or mn < 2.0: continue
                cost = abs(inside - 5.5) + 0.6 * abs(vb - 10.3) + 0.3 * (cen - 3.5)
                if best is None or cost < best[0]: best = (cost, bx, by, mx, my, cen, mn, inside, vb)
        res[s] = best
    return res

rep = {}
for k, g in G.items():
    (xr, yr), (xl, yl) = g['CR'], g['CL']
    bp = place_bites(g)
    g['bites'] = {s: (round(b[1], 1), round(b[2], 1)) for s, b in bp.items()}
    xs = np.arange(xr, xl + 0.01, 0.5)
    opening = [ll(g, x) - interp(g['ul_bot'], x) for x in xs]
    io = int(np.argmax(opening))
    r = dict(name=g['name'], refs=g['refs'], width_x=xl - xr, width_euclid=round(float(np.hypot(xl - xr, yl - yr)), 1),
             frac_ipd=round((xl - xr) / IPD, 3), CR_v=round(chord(xr) - yr, 2), CL_v=round(chord(xl) - yl, 2),
             centre_line_v=round(chord(841) - interp(g['ul_bot'], 841), 2),
             upper_thick_centre=round(interp(g['ul_bot'], 841) - interp(g['upper_top'], 841), 1),
             lower_thick_centre=round(interp(g['lower_bot'], 841) - ll(g, 841), 1),
             max_opening=round(float(opening[io]), 1), max_opening_x=float(xs[io]),
             upper_top_min_y_ring=round(min(interp(g['upper_top'], x) for x in range(824, 852)), 2),
             lower_bottom_max_y=max(y for _, y in g['lower_bot']),
             corners_inside_iris_lines=bool(xr >= 792 and xl <= 882), corners_in_flat_field=bool(xr >= 797 and xl <= 897))
    if 'teeth_bot' in g:
        r['upper_teeth_h_centre'] = round(interp(g['teeth_bot'], 841) - interp(g['ul_bot'], 841), 1)
    r['bites'] = {s: dict(pos=(round(b[1],1), round(b[2],1)), move=(b[3], b[4]), skin_gap_centre=b[5], skin_gap_min_over_core=b[6],
                         inside_corner_x=round(b[7],1), v_below_chord=round(b[8],1)) for s, b in bp.items()}
    rep[k] = r
json.dump(dict(chord='y = 459.3 - 0.105*(x - 841)', IPD=IPD, options=G, lids=LIDS, derived=rep), open(OUT + '/plan_geometry.json', 'w'), indent=1, default=str)
for k, r in rep.items(): print(k, json.dumps(r))

# overlay 6x on x 792-892, y 436-486
X0, Y0, X1, Y1, S = 792, 436, 892, 486, 6
im = Image.open(BASE).convert('RGB').crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * S, (Y1 - Y0) * S), Image.NEAREST)
P = lambda pts: [((x - X0 + .5) * S, (y - Y0 + .5) * S) for x, y in pts]
tiles = []
for k, g in G.items():
    t = im.copy(); d = ImageDraw.Draw(t, 'RGBA')
    d.line(P([(X0, chord(X0)), (X1, chord(X1))]), fill=(255, 255, 255, 180), width=1)
    tx = g['teeth']['x']; xs = np.arange(tx[0], tx[1] + 0.01, 0.25)
    bot = (lambda x: interp(g['teeth_bot'], x)) if 'teeth_bot' in g else (lambda x: ll(g, x))
    if 'teeth_bot' in g:
        poly = [(x, interp(g['teeth_bot'], x)) for x in xs] + [(x, ll(g, x)) for x in xs[::-1]]
        d.polygon(P(poly), fill=(110, 20, 30, 230))
    poly = [(x, interp(g['ul_bot'], x)) for x in xs] + [(x, bot(x)) for x in xs[::-1]]
    d.polygon(P(poly), fill=(245, 240, 242, 235))
    for cn in g.get('canines', []):
        (x0, _), (x1, _), (xt, dy) = cn; yb = interp(g['ul_bot'], (x0 + x1) / 2)
        yt = bot(xt) + float(dy) if 'teeth_bot' in g else ll(g, xt) - 0.3
        d.polygon(P([(x0, interp(g['ul_bot'], x0)), (x1, interp(g['ul_bot'], x1)), (xt, yt)]), fill=(255, 255, 255, 255), outline=(150, 80, 80, 255))
    d.line(P(g['upper_top']), fill=(0, 140, 255), width=2)
    d.line(P(g['lower_bot']), fill=(0, 200, 0), width=2)
    d.line(P(g['ul_bot']), fill=(255, 0, 0), width=3)
    if 'll_top' in g: d.line(P(g['ll_top']), fill=(255, 140, 0), width=2)
    for c in ('crease', 'crease_R', 'sneer_mark'):
        if c in g: d.line(P(g[c]), fill=(255, 0, 255), width=2)
    for s, (bx, by) in g['bites'].items():
        cx, cy = (bx - X0 + .5) * S, (by - Y0 + .5) * S; d.ellipse([cx - 3 * S, cy - 3 * S, cx + 3 * S, cy + 3 * S], outline=(255, 220, 0), width=3)
    d.rectangle([0, 0, 380, 22], fill=(0, 0, 0)); d.text((4, 4), f"{k} {g['name']}  {rep[k]['width_x']} px = {rep[k]['frac_ipd']} IPD", fill=(255, 255, 0))
    tiles.append(t)
W, H = tiles[0].size; sheet = Image.new('RGB', (W * 2 + 10, H * 2 + 10), (40, 40, 40))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * (W + 10), (i // 2) * (H + 10)))
sheet.save(OUT + '/geometry_overlay_6x.png')
