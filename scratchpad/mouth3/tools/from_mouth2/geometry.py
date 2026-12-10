"""Planned geometry for the wide-mouth options W1-W4 (image px on the 1664x2496 base).
Writes mouth2/measure/plan_geometry.json and mouth2/measure/geometry_overlay_6x.png and prints the checks."""
import json, numpy as np
from PIL import Image, ImageDraw
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/fly_closed/final/clothed_front.png'
OUT = SCR + '/mouth2/measure'
chord = lambda x: 459.3 - 0.105 * (x - 841.0)
BASE_BITES = {'R': (823.2, 471.8), 'L': (856.8, 469.0)}

G = {
 'W1': dict(name='wide smug', CR=(811, 462.5), CL=(877, 447.5),
   line=[(811,462.5),(820,461.6),(830,460.5),(841,459.0),(852,457.8),(861,456.6),(867,454.6),(872,451.6),(877,447.5)],
   upper_top=[(811,462.5),(818,458.6),(826,455.0),(835,451.3),(841,452.0),(847,451.0),(856,451.6),(864,451.4),(870,449.8),(877,447.5)],
   lower_bot=[(811,462.5),(818,465.5),(826,468.5),(834,470.2),(841,470.5),(848,470.0),(856,467.6),(863,464.0),(869,459.5),(874,453.0),(877,447.5)],
   crease=[(879.5,446.0),(881.0,449.0),(880.5,452.0)],
   bites={'R': (816.2, 471.8), 'L': (868.8, 466.0)}),
 'W2': dict(name='cocky parted smirk', CR=(814, 462.1), CL=(876, 449.0),
   line=[(814,462.1),(824,461.1),(834,459.9),(841,458.8),(848,457.4),(856,456.0),(863,454.6),(869,452.6),(873,450.8),(876,449.0)],
   lower_top=[(838,459.3),(845,460.8),(852,461.0),(859,460.0),(865,458.0),(870,455.0),(873.5,452.0),(876,449.0)],
   upper_top=[(814,462.1),(821,458.3),(829,454.6),(836,451.6),(841,452.2),(846,451.4),(855,451.4),(864,450.8),(870,449.6),(876,449.0)],
   lower_bot=[(814,462.1),(822,465.8),(831,469.0),(841,471.0),(850,470.8),(858,468.8),(865,464.2),(871,457.5),(876,449.0)],
   teeth=dict(x=(842,868), full_x=(848,860), max_h=2.0),
   crease=[(878.5,447.5),(880.0,450.5),(879.5,453.5)],
   bites={'R': (816.2, 471.8), 'L': (868.8, 466.0)}),
 'W3': dict(name='sly smile', CR=(806, 460.0), CL=(878, 446.6),
   line=[(806,460.0),(812,461.2),(820,461.4),(830,460.6),(841,459.4),(852,458.2),(861,456.9),(868,454.6),(873,451.2),(878,446.6)],
   upper_top=[(806,460.0),(812,457.4),(820,454.6),(829,452.0),(836,451.0),(841,451.8),(846,450.8),(855,451.0),(864,450.6),(871,449.2),(878,446.6)],
   lower_bot=[(806,460.0),(811,463.4),(818,466.8),(826,469.6),(834,471.2),(841,471.6),(849,471.0),(857,468.8),(864,465.0),(870,459.6),(875,452.6),(878,446.6)],
   highlight=dict(x=(834,856), rows=2, strength=0.9),
   crease=[(880.5,445.0),(882.0,448.0),(881.5,451.0)], crease_R=[(803.8,458.2),(803.2,461.0)],
   bites={'R': (811.2, 471.8), 'L': (869.8, 466.0)}),
 'W4': dict(name='bitchy smirk-sneer', CR=(815, 462.0), CL=(875, 450.0),
   line=[(815,462.0),(825,461.0),(835,459.9),(843,459.1),(848,457.4),(853,455.6),(858,454.9),(863,455.2),(867,454.6),(871,452.6),(875,450.0)],
   lower_top=[(843,459.1),(850,458.4),(856,457.8),(861,457.3),(865,456.4),(868,455.0),(871,452.8),(875,450.0)],
   upper_top=[(815,462.0),(822,458.4),(830,455.0),(836,452.4),(841,452.6),(846,450.8),(852,449.0),(858,448.4),(864,449.0),(870,449.4),(875,450.0)],
   lower_bot=[(815,462.0),(822,465.4),(830,468.2),(838,469.6),(845,469.6),(853,468.4),(860,466.0),(866,462.6),(871,457.4),(875,450.0)],
   canine=[(857.0,455.0),(861.0,455.1),(859.2,458.0)], incisor=dict(x=(849,856), h=1.0),
   crease=[(877.5,449.0),(878.5,452.0)], sneer_mark=[(866.0,446.0),(867.0,448.5)],
   bites={'R': (819.2, 471.8), 'L': (866.8, 468.0)}),
}
def interp(pts, x):
    xs, ys = zip(*pts); return float(np.interp(x, xs, ys))

rep = {}
for k, g in G.items():
    (xr, yr), (xl, yl) = g['CR'], g['CL']
    r = dict(name=g['name'], width_x=xl - xr, width_euclid=round(float(np.hypot(xl - xr, yl - yr)), 1),
             frac_ipd=round((xl - xr) / 122.0, 3), CR_v=round(chord(xr) - yr, 2), CL_v=round(chord(xl) - yl, 2),
             centre_thick_upper=round(interp(g['line'], 841) - interp(g['upper_top'], 841), 1),
             centre_thick_lower=round(interp(g['lower_bot'], 841) - interp(g.get('lower_top', g['line']), 841) if 'lower_top' in g and g['lower_top'][0][0] <= 841 else interp(g['lower_bot'], 841) - interp(g['line'], 841), 1),
             upper_top_min_y_over_ring=min(interp(g['upper_top'], x) for x in range(824, 852)),
             lower_bottom_max_y=max(y for _, y in g['lower_bot']))
    bites = {}
    for s, (bx, by) in g['bites'].items():
        ox, oy = BASE_BITES[s]
        edge = interp(g['lower_bot'], bx)
        bites[s] = dict(pos=(bx, by), move=(round(bx - ox, 1), round(by - oy, 1)), v_below_chord=round(by - chord(bx), 1),
                        lip_edge_y=round(edge, 1), skin_gap_to_core=round((by - 2.5) - edge, 1))
    r['bites'] = bites
    rep[k] = r
json.dump(dict(chord='y = 459.3 - 0.105*(x - 841)', options=G, derived=rep), open(OUT + '/plan_geometry.json', 'w'), indent=1)
for k, r in rep.items(): print(k, json.dumps(r))

# overlay, 6x on x 792-892, y 436-486
X0, Y0, X1, Y1, S = 792, 436, 892, 486, 6
im = Image.open(BASE).convert('RGB').crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * S, (Y1 - Y0) * S), Image.NEAREST)
tiles = []
for k, g in G.items():
    t = im.copy(); d = ImageDraw.Draw(t)
    P = lambda pts: [((x - X0 + .5) * S, (y - Y0 + .5) * S) for x, y in pts]
    d.line(P([(X0, chord(X0)), (X1, chord(X1))]), fill=(255, 255, 255), width=1)
    d.line(P(g['upper_top']), fill=(0, 140, 255), width=2)
    d.line(P(g['lower_bot']), fill=(0, 200, 0), width=2)
    d.line(P(g['line']), fill=(255, 0, 0), width=3)
    if 'lower_top' in g: d.line(P(g['lower_top']), fill=(255, 140, 0), width=2)
    if 'teeth' in g:
        tx = g['teeth']['x']; pts = [(x, interp(g['line'], x)) for x in range(tx[0], tx[1] + 1)]
        d.line(P(pts), fill=(250, 250, 250), width=int(S * 1.5))
    if 'canine' in g: d.polygon(P(g['canine']), fill=(250, 250, 250), outline=(120, 0, 120))
    for c in ('crease', 'crease_R', 'sneer_mark'):
        if c in g: d.line(P(g[c]), fill=(255, 0, 255), width=2)
    for s, (bx, by) in g['bites'].items():
        cx, cy = (bx - X0 + .5) * S, (by - Y0 + .5) * S; d.ellipse([cx - 3 * S, cy - 3 * S, cx + 3 * S, cy + 3 * S], outline=(255, 220, 0), width=3)
    d.rectangle([0, 0, 330, 22], fill=(0, 0, 0)); d.text((4, 4), f"{k} {g['name']}  {rep[k]['width_x']} px = {rep[k]['frac_ipd']} IPD", fill=(255, 255, 0))
    tiles.append(t)
W, H = tiles[0].size; sheet = Image.new('RGB', (W * 2 + 10, H * 2 + 10), (40, 40, 40))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * (W + 10), (i // 2) * (H + 10)))
sheet.save(OUT + '/geometry_overlay_6x.png')
