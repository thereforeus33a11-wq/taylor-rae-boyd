import json
import numpy as np
from PIL import Image, ImageDraw
import cen
P = dict(cen.CLOTHED + cen.BARE)
# kind: line (ink stroke) / shade (multiply band, polygon or polyline+width) ; status: missing / weak / ok
F = [
 dict(id='spine', status='missing', kind='line', imgs='both', pts=[(832,896),(832,912),(831.5,928),(831,942)]),
 dict(id='spine_groove_soft', status='missing', kind='shade', imgs='bare', pts=[(831,942),(830.5,965),(830,990)], width=6),
 dict(id='sacral_V_left', status='missing', kind='shade', imgs='both', pts=[(756,915),(767,926),(778,936),(783,944)], width=8),
 dict(id='sacral_V_right', status='missing', kind='shade', imgs='both', pts=[(900,915),(889,926),(878,936),(873,944)], width=8),
 dict(id='sacral_V_left_pale_tail', status='missing', kind='shade', imgs='bare', pts=[(783,944),(782,958)], width=8),
 dict(id='sacral_V_right_pale_tail', status='missing', kind='shade', imgs='bare', pts=[(873,944),(878,958)], width=8),
 dict(id='sacral_diamond_low_left', status='missing', kind='shade', imgs='bare', pts=[(781,977),(800,995),(818,1008),(828,1016)], width=11),
 dict(id='sacral_diamond_low_right', status='missing', kind='shade', imgs='bare', pts=[(879,977),(862,995),(844,1008),(834,1016)], width=11),
 dict(id='hair_cast_shadow_lumbar', status='weak', kind='shade', imgs='both', box=(650,872,1010,912)),
 dict(id='inner_contour_L', status='weak', kind='shade', imgs='bare', poly=[(829,1060),(829,1200),(818,1218),(800,1226),(760,1220),(778,1200),(794,1160),(806,1110),(816,1060)]),
 dict(id='inner_contour_R', status='weak', kind='shade', imgs='bare', poly=[(835,1060),(835,1200),(846,1218),(862,1228),(905,1222),(888,1200),(870,1160),(858,1110),(846,1060)]),
 dict(id='fold_core_shadow_L', status='missing', kind='shade', imgs='both', poly=[(805,1232),(760,1243),(700,1243),(668,1238),(700,1214),(740,1216),(780,1219),(800,1224)]),
 dict(id='fold_core_shadow_R', status='missing', kind='shade', imgs='both', poly=[(862,1236),(900,1244),(950,1245),(999,1238),(960,1220),(920,1214),(880,1214),(866,1222)]),
 dict(id='gluteal_fold_L_ink', status='ok', kind='line', imgs='both', pts=[(805,1232),(780,1240),(740,1244),(700,1243),(663,1239)]),
 dict(id='gluteal_fold_R_ink', status='ok', kind='line', imgs='both', pts=[(862,1236),(890,1243),(940,1246),(999,1238)]),
 dict(id='cleft', status='ok', kind='line', imgs='bare', pts=[(826,1016),(828,1100),(828,1198)]),
 dict(id='crotch_closure', status='ok', kind='shade', imgs='bare', box=(816,1200,862,1236)),
 dict(id='dimples', status='ok', kind='line', imgs='bare', box=(776,960,886,980)),
 dict(id='axillary_L', status='ok', kind='line', imgs='bare', pts=[(648,562),(667,608)]),
 dict(id='axillary_R', status='ok', kind='line', imgs='bare', pts=[(1038,559),(1018,604)]),
 dict(id='elbow_L', status='ok', kind='line', imgs='both', box=(550,810,606,858)),
 dict(id='elbow_R', status='ok', kind='line', imgs='both', box=(1064,818,1116,868)),
 dict(id='knee_L', status='ok', kind='line', imgs='both', box=(636,1636,724,1720)),
 dict(id='knee_R', status='ok', kind='line', imgs='both', box=(924,1630,1010,1720)),
 dict(id='achilles_L', status='ok', kind='line', imgs='both', box=(664,2245,712,2320)),
 dict(id='achilles_R', status='ok', kind='line', imgs='both', box=(940,2250,990,2320)),
 dict(id='thigh_R_highlight', status='ok', kind='shade', imgs='both', box=(965,1280,990,1520)),
]
COL = {'missing': (230, 0, 160), 'weak': (255, 140, 0), 'ok': (0, 170, 60)}

def draw(base, which, name, crop=(520, 520, 1150, 2400), s=1.0):
    im = Image.open(base).convert('RGB')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for f in F:
        if f['imgs'] not in ('both', which):
            continue
        c = COL[f['status']]
        if 'pts' in f:
            w = 3 if f['kind'] == 'line' else max(3, f.get('width', 6))
            a = 255 if f['kind'] == 'line' else 120
            d.line(f['pts'], fill=c + (a,), width=w)
        if 'poly' in f:
            d.polygon(f['poly'], fill=c + (70,), outline=c + (255,))
        if 'box' in f:
            d.rectangle(f['box'], outline=c + (255,), width=2)
    out = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB').crop(crop)
    if s != 1.0:
        out = out.resize((int(out.width * s), int(out.height * s)), Image.LANCZOS)
    out.save(cen.OUT + name)

draw(P['v14b'], 'bare', 'targets_v14_bare_full.png', s=0.5)
draw(P['v14c'], 'clothed', 'targets_v14_clothed_full.png', s=0.5)
draw(P['v14b'], 'bare', 'targets_v14_bare_torso.png', crop=(620, 860, 1040, 1270), s=1.6)
draw(P['v14c'], 'clothed', 'targets_v14_clothed_torso.png', crop=(620, 860, 1040, 1270), s=1.6)
json.dump(F, open(cen.OUT + 'back_census_targets.json', 'w'), indent=1)
