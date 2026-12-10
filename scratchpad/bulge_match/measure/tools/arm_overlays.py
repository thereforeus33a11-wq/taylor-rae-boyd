"""Overlay crops of the DISPLAY set only (fly_closed/final). Writes measure/overlay_arm_*.png."""
import json
import pickle
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, '.')
from common import DISP, OUT, W, H

MIR = W - 1
J = json.load(open(OUT + 'tools/_arm.json'))
FB = json.load(open(OUT + 'tools/_arm_fb.json'))
RB = json.load(open(OUT + 'tools/_arm_rebuild.json'))
PK = pickle.load(open(OUT + 'tools/_arm_masks.pkl', 'rb'))
RP = pickle.load(open(OUT + 'tools/_arm_rebuild.pkl', 'rb'))
IL = Image.open(DISP + 'clothed_hisleft.png').convert('RGB')
IR = Image.open(DISP + 'clothed_hisright.png').convert('RGB')
IRm = IR.transpose(Image.FLIP_LEFT_RIGHT)

C = dict(edge=(0, 220, 255), hem=(255, 255, 0), sh=(255, 140, 0), elbow=(255, 0, 80), fore=(0, 255, 120),
         cuff=(255, 255, 255), glove=(255, 200, 0), tip=(0, 255, 255), body=(180, 120, 255), ghost=(255, 0, 255))


def outline(mask):
    return mask & ~ndi.binary_erosion(mask)


def panel(img, name, box, s, ghost=None):
    x0, y0, x1, y1 = box
    im = img.crop(box).resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    P = lambda x, y: ((x - x0) * s, (y - y0) * s)
    v = J['views'][name]
    mk = PK['MK'][name]
    # arm edges
    for y, (a, b) in mk['arm'].items():
        if y % 3 == 0 and y0 <= y < y1:
            for x in (a, b):
                d.point(P(x, y), fill=C['edge'])
    # glove + hand outline
    for m, col in ((mk['glove'], C['glove']), (mk['hand'], C['tip'])):
        ys, xs = np.where(outline(m))
        for yy, xx in zip(ys[::3], xs[::3]):
            d.point(P(xx, yy), fill=col)
    # shoulder rim points + circle + highlight
    for xx, yy in mk['rim']:
        d.point(P(xx, yy), fill=C['sh'])
    jc = v['shoulder']['rim_circle_fit(joint estimate)']
    cx, cy, r = jc['cx'], jc['cy'], jc['r']
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], outline=C['sh'])
    d.line([P(cx - 6, cy), P(cx + 6, cy)], fill=C['sh'], width=2)
    d.line([P(cx, cy - 6), P(cx, cy + 6)], fill=C['sh'], width=2)
    d.text(P(cx + 8, cy - 4), 'joint %d,%d' % (cx, cy), fill=C['sh'])
    # hem
    for xx, yy in PK['V'][name]['hem'].items():
        d.point(P(xx, yy), fill=C['hem'])
    hm = v['sleeve_hem_on_arm']['rows_min_median_max']
    d.text(P(1000, hm[1] - 6), 'hem %d (%d-%d)' % (hm[1], hm[0], hm[2]), fill=C['hem'])
    # elbow
    e = v['elbow']['primary(blush centroid row, arm centre x)']
    d.line([P(e['x_front_edge'] - 10, e['row']), P(e['x_back_edge'] + 10, e['row'])], fill=C['elbow'], width=2)
    d.text(P(e['x_back_edge'] + 12, e['row'] - 6), 'elbow %d' % e['row'], fill=C['elbow'])
    _ys = [y for y in mk['arm'] if 840 <= y <= 1010]
    _mx = max(mk['arm'][y][1] for y in _ys)
    _ry = int(np.median([y for y in _ys if mk['arm'][y][1] >= _mx]))
    d.ellipse([P(_mx - 4, _ry - 4), P(_mx + 4, _ry + 4)], outline=C['elbow'], width=2)
    # forearm line
    fa = v['forearm']['x_centre_at_rows']
    pts = [P(x, int(y)) for y, x in fa.items()]
    d.line(pts, fill=C['fore'], width=2)
    # cuff
    w = v['wrist_cuff']
    d.line([P(*w['cuff_top_front']), P(*w['cuff_top_back'])], fill=C['cuff'], width=2)
    d.text(P(w['cuff_top_back'][0] + 40, w['cuff_top_mid'][1] - 6), 'cuff %d' % w['cuff_top_mid'][1], fill=C['cuff'])
    # glove box, knuckle row, tips
    g = v['glove']['box_x0y0x1y1']
    d.rectangle([P(g[0], g[1]), P(g[2], g[3])], outline=C['glove'])
    k = v['glove']['knuckle_row(finger skin tops, median)']
    d.text(P(g[2] + 4, k - 6), 'knuckle %d' % k, fill=C['glove'])
    for f in v['fingers_front_to_back']:
        tx, ty = f['tip_lowest']
        d.ellipse([P(tx - 3, ty - 3), P(tx + 3, ty + 3)], fill=C['tip'])
    if v['thumb']:
        tx, ty = v['thumb']['tip_lowest']
        d.ellipse([P(tx - 3, ty - 3), P(tx + 3, ty + 3)], fill=C['tip'])
    lt = v['fingertip_lowest']
    d.text(P(g[2] + 4, lt[1] - 6), 'tip %d' % lt[1], fill=C['tip'])
    hb = v['hand_box_x0y0x1y1(glove+thumb+fingers+nails)']
    d.rectangle([P(hb[0], hb[1]), P(hb[2], hb[3])], outline=C['tip'])
    # body: butt crease + back-most + waistband top at front
    bc = v['body_context']
    cr = bc['butt_crease(back-edge max concave bend 1240-1420)']
    d.line([P(cr['x'] - 60, cr['row']), P(cr['x'] + 15, cr['row'])], fill=C['body'], width=2)
    d.text(P(cr['x'] - 60, cr['row'] + 2), 'crease %d' % cr['row'], fill=C['body'])
    bm = bc['butt_back_most']
    d.line([P(bm['x'] - 40, bm['row']), P(bm['x'] + 10, bm['row'])], fill=C['body'], width=2)
    d.text(P(bm['x'] - 40, bm['row'] - 14), 'butt %d' % bm['row'], fill=C['body'])
    if ghost is not None:
        gm = ghost
        ys, xs = np.where(outline(gm))
        for yy, xx in zip(ys[::2], xs[::2]):
            if y0 <= yy < y1 and x0 <= xx < x1:
                d.point(P(xx, yy), fill=C['ghost'])
    d.text((4, 4), name + (' (mirrored)' if name == 'hisright' else ''), fill=(255, 255, 255))
    return im


# ---- overlay 1: both side views, landmarks; his-right panel carries the his-left arm outline (dx+2, dy0) in magenta
box = (700, 470, 1100, 1500)
s = 0.8
pL = panel(IL, 'hisleft', box, s)
pR = panel(IRm, 'hisright', box, s, ghost=RP['T2'])
out = Image.new('RGB', (pL.width * 2 + 8, pL.height), 'white')
out.paste(pL, (0, 0))
out.paste(pR, (pL.width + 8, 0))
out.save(OUT + 'overlay_arm_sides.png')

# ---- overlay 2: his-right rebuild map (mirrored | original orientation), 1x
S = RB['hisright_structures']
S2 = RB['hisright_structures_2']


def rebuild_panel(img, mirrored):
    bx = (740, 760, 1030, 1480) if mirrored else (MIR - 1030, 760, MIR - 740, 1480)
    x0, y0, x1, y1 = bx
    im = img.crop(bx).convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    tx = (lambda x: x - x0) if mirrored else (lambda x: (MIR - x) - x0)
    unc = RP['UNC']
    ys, xs = np.where(unc)
    for yy, xx in zip(ys, xs):
        if y0 <= yy < y1:
            d.point((tx(xx), yy - y0), fill=(255, 120, 0, 110))
    for m, col in ((RP['T2'], (0, 230, 255, 255)), (RP['MB'], (255, 0, 200, 255))):
        ys, xs = np.where(outline(m))
        for yy, xx in zip(ys, xs):
            if y0 <= yy < y1:
                d.point((tx(xx), yy - y0), fill=col)

    def rect(b, col, label):
        X0, X1 = sorted((tx(b[0]), tx(b[2])))
        d.rectangle([X0, b[1] - y0, X1, b[3] - y0], outline=col)
        d.text((X1 + 3, b[1] - y0), label, fill=col)
    rect(S['back_tab']['box_mirrored'], (255, 255, 0, 255), 'tab')
    rect(S2['back_pocket_welt']['ridge_box_mirrored(+-3 rows)'], (255, 255, 0, 255), 'welt')
    run = max(S2['dark_band_below_current_fingertips']['columns_darker_by_3plus(mid rows vs rows above/below)'],
              key=lambda r: r[1] - r[0])
    rect([790, 1300, 926, 1320], (255, 80, 80, 255), 'dark band 1302-1318')
    # seam line (extrapolated dashed above 1320)
    sx = S['side_seam']['x_at']
    for y in range(1040, 1480, 6):
        xs_ = np.interp(y, [1100, 1500], [sx['1100'], sx['1500']])
        col = (0, 255, 0, 255) if y >= 1320 else (0, 255, 0, 140)
        d.line([(tx(xs_), y - y0), (tx(xs_), y - y0 + 3)], fill=col)
    d.text((tx(sx['1400']) + 3, 1400 - y0), 'seam x%d' % (sx['1400'] if mirrored else MIR - sx['1400']), fill=(0, 255, 0, 255))
    # waistband top line
    wl = S2['waistband_lines']['top_y_at_x']
    wbc = S['waistband_by_column']
    pts = [(int(x), v['top']) for x, v in wbc.items() if v and not v['under_current_arm_or_hand']]
    for x, y in pts:
        d.ellipse([tx(x) - 2, y - y0 - 2, tx(x) + 2, y - y0 + 2], outline=(200, 200, 255, 255))
    for x in range(850, 965, 4):
        y = np.interp(x, [850, 960], [1028, 1012])
        d.point((tx(x), y - y0), fill=(200, 200, 255, 255))
    d.text((tx(980), 1000 - y0), 'band top', fill=(200, 200, 255, 255))
    # pocket curve
    for x, y, v, und in S2['front_pocket_curve_ridge_every5']:
        if y is not None and not und:
            d.point((tx(x), y - y0), fill=(255, 255, 255, 255))
    d.text((4, 4), 'his-right ' + ('mirrored' if mirrored else 'original'), fill=(255, 255, 255, 255))
    d.text((4, 16), 'magenta = arm/hand today, cyan = his-left arm dx+2 dy0, orange = to rebuild', fill=(255, 255, 255, 255))
    for y in range(800, 1480, 50):
        d.line([(0, y - y0), (8, y - y0)], fill=(255, 255, 255, 255))
        d.text((10, y - y0 - 5), str(y), fill=(255, 255, 255, 255))
    return Image.alpha_composite(im, ov).convert('RGB')


a = rebuild_panel(IRm, True)
b = rebuild_panel(IR, False)
out = Image.new('RGB', (a.width * 2 + 8, a.height), 'white')
out.paste(a, (0, 0))
out.paste(b, (a.width + 8, 0))
out.save(OUT + 'overlay_arm_rebuild_hisright.png')

# ---- overlay 3: hand heights, four views, 0.5x strip rows 800-1500
rows = (820, 1500)
s = 0.5
strips = []
for nm, img, bx in (('front', Image.open(DISP + 'clothed_front.png').convert('RGB'), (200, 820, 1464, 1500)),
                    ('his-left', IL, (650, 820, 1100, 1500)),
                    ('his-right (mirrored)', IRm, (650, 820, 1100, 1500)),
                    ('back', Image.open(DISP + 'clothed_back.png').convert('RGB'), (200, 820, 1464, 1500))):
    c = img.crop(bx).resize((int((bx[2] - bx[0]) * s), int((bx[3] - bx[1]) * s)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    d.text((4, 4), nm, fill=(255, 255, 255))
    strips.append((nm, c, bx))
Wt = sum(c.width for _, c, _ in strips) + 8 * 3
out = Image.new('RGB', (Wt, strips[0][1].height), 'white')
x = 0
for nm, c, bx in strips:
    out.paste(c, (x, 0))
    x += c.width + 8
d = ImageDraw.Draw(out)
lines = [('cuff', [FB['front']['his_right']['cuff_top_row_median'], FB['front']['his_left']['cuff_top_row_median'],
                   J['views']['hisleft']['wrist_cuff']['cuff_top_mid'][1], J['views']['hisright']['wrist_cuff']['cuff_top_mid'][1],
                   FB['back']['his_left']['cuff_top_row_median'], FB['back']['his_right']['cuff_top_row_median']], (255, 255, 255)),
         ('tip', [FB['front']['his_right']['fingertip_lowest_row'], FB['front']['his_left']['fingertip_lowest_row'],
                  J['views']['hisleft']['fingertip_lowest'][1], J['views']['hisright']['fingertip_lowest'][1],
                  FB['back']['his_left']['fingertip_lowest_row'], FB['back']['his_right']['fingertip_lowest_row']], (0, 255, 255)),
         ('elbow', [FB['front']['his_right']['elbow_blush_centroid'][1], FB['front']['his_left']['elbow_blush_centroid'][1],
                    J['views']['hisleft']['elbow']['primary(blush centroid row, arm centre x)']['row'],
                    J['views']['hisright']['elbow']['primary(blush centroid row, arm centre x)']['row'],
                    FB['back']['his_left']['elbow_blush_centroid'][1], FB['back']['his_right']['elbow_blush_centroid'][1]], (255, 0, 80))]
offs = []
x = 0
for nm, c, bx in strips:
    offs.append((x, c.width))
    x += c.width + 8
for lab, vals, col in lines:
    # front: two hands (his right image-left half, his left image-right half); sides one; back two
    segs = [(offs[0][0], offs[0][0] + offs[0][1] // 2, vals[0]), (offs[0][0] + offs[0][1] // 2, offs[0][0] + offs[0][1], vals[1]),
            (offs[1][0], offs[1][0] + offs[1][1], vals[2]), (offs[2][0], offs[2][0] + offs[2][1], vals[3]),
            (offs[3][0], offs[3][0] + offs[3][1] // 2, vals[4]), (offs[3][0] + offs[3][1] // 2, offs[3][0] + offs[3][1], vals[5])]
    for xa, xb, yv in segs:
        yy = (yv - rows[0]) * s
        d.line([(xa, yy), (xb, yy)], fill=col, width=1)
        d.text((xa + 2, yy - 11), '%s %d' % (lab, yv), fill=col)
out.save(OUT + 'overlay_arm_four_views.png')
print('ok')
