"""Overlay crops of the DISPLAY set only + summary block in MEASURE.json."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, '.')
from common import DISP, OUT, W, H, load, front_edge, back_edge

R = json.load(open(OUT + 'MEASURE.json'))
Z = np.load(OUT + 'tools/_profiles.npz')
ys, xa, xb, xa_s, xb_s = Z['ys'], Z['xa'], Z['xb'], Z['xa_s'], Z['xb_s']
top, pk, bot = int(Z['top']), int(Z['pk']), int(Z['bot'])
A = load(DISP + 'clothed_hisleft.png')
B = load(DISP + 'clothed_hisright.png', mirror=True)
F = load(DISP + 'clothed_front.png')

# ---------------------------------------------------------------- extra bulge rows (alternative definitions)
fly_R = R['bulge_profile']['hisright']['fly_line_x_median_1150_1190']
sel = (ys < pk) & (ys >= 1150)
top1 = int(ys[sel][np.where(xb_s[sel] >= fly_R - 1.0)[0].max()] + 1)
sel2 = (ys > pk) & (ys <= 1340)
back_to_fly = int(ys[sel2][np.where(xb_s[sel2] >= fly_R)[0].min()])
R['bulge_profile']['hisright']['bulge_rows_alt'] = {
    'first_row_1px_ahead_of_fly_line': top1,
    'row_back_on_fly_line_below_peak': back_to_fly,
    'rows_ahead_of_fly_line': back_to_fly - top1,
    'peak': pk, 'junction_with_thigh(max concave bend)': bot,
}

# ---------------------------------------------------------------- summary / registration recommendation
an = R['anchors']
reg = R['registration']
dy_legs = [reg['legs_front_edge_1330_1990']['dy_best'], reg['legs_back_edge_1300_2000']['dy_best'],
           an['back_of_knee_row(min back edge 1520-1720)'][0] - an['back_of_knee_row(min back edge 1520-1720)'][1],
           an['kneecap_front_row'][0] - an['kneecap_front_row'][1],
           an['sole_bottom_row'][0] - an['sole_bottom_row'][1]]
R['summary'] = {
    'off_side': 'hisleft (clothed_hisleft.png): the jeans front at the crotch is a near-straight line; his-right and the front view carry the canon rounded bulge.',
    'hisright_bulge': {
        'rows_top_peak_bottom': [top, pk, bot], 'rows_ahead_of_fly_line': [top1, back_to_fly],
        'peak_x_mirrored': R['bulge_profile']['hisright']['most_forward_x_1150_1340'],
        'peak_x_original_image': round(1663 - R['bulge_profile']['hisright']['most_forward_x_1150_1340'], 1),
        'protrusion_over_fly_line_px': R['bulge_profile']['hisright']['protrusion_vs_fly_line_px'],
        'projection_vs_waistband_to_thigh_chord_px': R['bulge_profile']['hisright']['max_projection_vs_chord_px'],
        'undercut_peak_to_thigh_px': R['bulge_profile']['hisright']['undercut_peak_to_thigh_at_bottom_px'],
        'radius_of_curvature_at_peak_px': R['bulge_profile']['hisright']['circle_fit_peak+-20_radius_px'],
        'depth_peak_to_dark_line_behind_px': round(R['near_thigh_front_line']['hisright']['dark_line_x_median']
                                                   - R['bulge_profile']['hisright']['most_forward_x_1150_1340'], 1),
    },
    'hisleft_same_rows': {
        'x_top_peak_bottom': R['bulge_profile']['hisleft']['at_hisright_bulge_rows_same_rows']['x_top_peak_bottom'],
        'protrusion_over_fly_line_px': R['bulge_profile']['hisleft']['protrusion_vs_fly_line_px'],
        'projection_vs_chord_px_max': R['bulge_profile']['hisleft']['max_projection_vs_chord_px'],
        'straight_line_rms_residual_1180_1340_px': R['bulge_profile']['hisleft']['straightness_1180_1340']['rms_residual_px'],
        'circle_fit_radius_px': R['bulge_profile']['hisleft']['circle_fit_same_rows_radius_px'],
    },
    'front_view_bulge': {
        'U_width_px_widest': R['front_view_bulge']['U_widest']['width_px'],
        'U_widest_row': R['front_view_bulge']['U_widest']['row'],
        'U_bottom_row': R['front_view_bulge']['U_crease_bottom_row_at_seam'],
        'J_stitch_bottom_row': R['front_view_bulge']['fly_J_stitch_lowest_row'],
        'height_px_canon_top_1205': R['front_view_bulge']['height_px(canon top 1205 to U bottom)'],
    },
    'registration_for_transplant(his-right mirrored -> his-left)': {
        'dy_estimates_from_legs_knee_sole': dy_legs,
        'dy_recommended': 2,
        'dx_at_fly_line_1150_1190': round(R['bulge_profile']['hisleft']['fly_line_x_median_1150_1190'] - fly_R, 1),
        'dx_at_thigh_1320_1460': R['profile_diff_summary']['rows_1320_1460_mean_L_minus_R'],
        'dx_near_thigh_line': R['near_thigh_front_line']['hisleft']['dark_line_x_median'] - R['near_thigh_front_line']['hisright']['dark_line_x_median'],
        'waistband_top_row_offset(L-R)': an['waistband_top_at_front_row'][0] - an['waistband_top_at_front_row'][1],
        'note': ('legs, knees and soles register at dy 0..+4; the waistband front corner is 10 px lower on his-left '
                 '(band drawn lower, not a global shift). Horizontally his-left sits 5.3 px further forward at '
                 'the fly line but 21.8 px further forward at the thigh, so a rigid copy cannot match both: '
                 'place the mound on his-left\'s fly line (dx -5.3) and blend its lower curve into his-left\'s own '
                 'thigh line (about x 684 at rows 1290-1340).'),
    },
}

# ---------------------------------------------------------------- overlays (display set only)
S = 3
font = ImageFont.load_default()


def to_img(a, box, scale, gamma=0.6):
    x0, y0, x1, y1 = box
    c = a[y0:y1, x0:x1] / 255.0
    c = np.clip(c ** gamma * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(c).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.LANCZOS)


def poly(d, pts, box, scale, fill, width=2):
    x0, y0 = box[0], box[1]
    q = [((x - x0 + 0.5) * scale, (y - y0 + 0.5) * scale) for x, y in pts]
    d.line(q, fill=fill, width=width)


def hline(d, y, box, scale, fill, label):
    x0, y0, x1, _ = box
    yy = (y - y0 + 0.5) * scale
    for xx in range(0, (x1 - x0) * scale, 12):
        d.line([(xx, yy), (xx + 6, yy)], fill=fill, width=1)
    d.text(((x1 - x0) * scale - 150, yy - 12), label, fill=fill, font=font)


box = (610, 1050, 800, 1420)
rows = list(range(box[1], box[3]))
iA = to_img(A, box, S)
iB = to_img(B, box, S)
dA, dB = ImageDraw.Draw(iA), ImageDraw.Draw(iB)
ptsA = [(float(xa[y - ys[0]]), y) for y in rows if ys[0] <= y <= ys[-1]]
ptsB = [(float(xb[y - ys[0]]), y) for y in rows if ys[0] <= y <= ys[-1]]
CY, MG, YL, GR = (0, 230, 255), (255, 70, 200), (255, 220, 0), (120, 255, 120)
poly(dA, ptsB, box, S, MG, 2)          # his-right mirrored onto his-left
poly(dA, ptsA, box, S, CY, 2)
poly(dB, ptsB, box, S, MG, 2)
for d_, key, col in ((dA, 'hisleft', CY), (dB, 'hisright', MG)):
    ch = R['bulge_profile'][key]['chord']
    poly(d_, [tuple(ch['from_waistband_corner']), tuple(ch['to_upper_thigh'])], box, S, YL, 1)
for d_ in (dA, dB):
    hline(d_, top, box, S, GR, 'R top %d' % top)
    hline(d_, pk, box, S, GR, 'R peak %d' % pk)
    hline(d_, bot, box, S, GR, 'R bottom %d' % bot)
hline(dA, an['waistband_top_at_front_row'][0], box, S, CY, 'L band top %d' % an['waistband_top_at_front_row'][0])
hline(dB, an['waistband_top_at_front_row'][1], box, S, MG, 'R band top %d' % an['waistband_top_at_front_row'][1])
dA.text((8, 8), 'his-left (display)  cyan = his-left front edge', fill=CY, font=font)
dA.text((8, 22), 'magenta = his-right front edge, mirrored, dy 0', fill=MG, font=font)
dA.text((8, 36), 'yellow = waistband corner to thigh (y 1400) chord', fill=YL, font=font)
dB.text((8, 8), 'his-right (display), mirrored x\' = 1663 - x', fill=MG, font=font)
w, h = iA.size
pair = Image.new('RGB', (w * 2 + 12, h), (255, 255, 255))
pair.paste(iA, (0, 0))
pair.paste(iB, (w + 12, 0))
pair.save(OUT + 'overlay_crotch_profiles.png')

# front view
fb_ = R['front_view_bulge']
box = (720, 1170, 950, 1320)
iF = to_img(F, box, S)
dF = ImageDraw.Draw(iF)
for u in fb_['U_rows_every5']:
    for k in ('left_x', 'right_x'):
        if u[k] is not None:
            x, y = u[k], u['y']
            cx, cy = (x - box[0] + 0.5) * S, (y - box[1] + 0.5) * S
            dF.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=YL, width=2)
sx = (fb_['centre_seam_x'] - box[0] + 0.5) * S
dF.line([(sx, 0), (sx, (box[3] - box[1]) * S)], fill=MG, width=1)
hline(dF, 1205, box, S, GR, 'canon top 1205')
hline(dF, fb_['fly_J_stitch_lowest_row'], box, S, CY, 'J-stitch end %d' % fb_['fly_J_stitch_lowest_row'])
hline(dF, fb_['U_crease_bottom_row_at_seam'], box, S, GR, 'U bottom %d' % fb_['U_crease_bottom_row_at_seam'])
hline(dF, fb_['thigh_gap_top_row_at_seam'], box, S, (255, 140, 0), 'gap top %d' % fb_['thigh_gap_top_row_at_seam'])
dF.text((8, 8), 'front (display): yellow = U-crease valleys every 5 rows; magenta = centre seam x %d' % fb_['centre_seam_x'],
        fill=YL, font=font)
iF.save(OUT + 'overlay_front_bulge.png')

# registration / other mismatches: both side views side by side at 0.5x, anchor rows and hand/rip boxes
sc = 0.5
box = (450, 40, 1250, 2470)
def half(a):
    c = a[box[1]:box[3], box[0]:box[2]].astype(np.uint8)
    return Image.fromarray(c).resize((int((box[2] - box[0]) * sc), int((box[3] - box[1]) * sc)), Image.LANCZOS)
hA_, hB_ = half(A), half(B)
for im, key, col in ((hA_, 'hisleft', CY), (hB_, 'hisright', MG)):
    d = ImageDraw.Draw(im)
    idx = 0 if key == 'hisleft' else 1
    marks = [('head', an['head_top_row'][idx]), ('band', an['waistband_top_at_front_row'][idx]),
             ('butt', an['butt_back_most'][key]['row']), ('knee', an['back_of_knee_row(min back edge 1520-1720)'][idx]),
             ('boot', an['boot_top_front_row(front-edge jump)'][idx]), ('sole', an['sole_bottom_row'][idx])]
    for nm, y in marks:
        yy = (y - box[1]) * sc
        d.line([(0, yy), (im.size[0], yy)], fill=col, width=1)
        d.text((4, yy - 11), '%s %d' % (nm, y), fill=col, font=font)
    hd = R['hands'][key]
    gy0 = hd['forearm_skin_bottom_row(glove top)']
    gy1 = hd['finger_skin_bottom_row']
    gx0 = hd['thumb_skin']['x'][0]
    gx1 = hd['finger_skin_x'][1]
    d.rectangle([(gx0 - box[0]) * sc, (gy0 - box[1]) * sc, (gx1 - box[0]) * sc, (gy1 - box[1]) * sc], outline=YL, width=2)
    d.text(((gx1 - box[0]) * sc + 3, (gy0 - box[1]) * sc), 'hand %d-%d' % (gy0, gy1), fill=YL, font=font)
    for r_ in R['rip_skin_windows_y1100_2010'][key + '_clusters']:
        d.rectangle([(r_['x'][0] - box[0]) * sc - 2, (r_['y'][0] - box[1]) * sc - 2,
                     (r_['x'][1] - box[0]) * sc + 2, (r_['y'][1] - box[1]) * sc + 2], outline=GR, width=1)
    d.text((4, 4), key + (' (mirrored)' if key == 'hisright' else ''), fill=col, font=font)
w, h = hA_.size
reg_img = Image.new('RGB', (w * 2 + 10, h), (255, 255, 255))
reg_img.paste(hA_, (0, 0))
reg_img.paste(hB_, (w + 10, 0))
reg_img.save(OUT + 'overlay_registration_sides.png')

json.dump(R, open(OUT + 'MEASURE.json', 'w'), indent=1)
print(json.dumps(R['summary'], indent=1))
print(R['bulge_profile']['hisright']['bulge_rows_alt'])
