"""Accessory kit: sprites cut from the layers, landmark frames, anchor table, and a stamping demo
(vampire bites placed on a COPY of the v2 his-right profile from landmarks)."""
import numpy as np, cv2, json, os, math, shutil
from PIL import Image, ImageDraw

import os, sys
A = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work folder (src/clothed_front_v2.png, work/, layers/)')
K = A + '/kit'
os.makedirs(K + '/sprites', exist_ok=True)
os.makedirs(K + '/demo', exist_ok=True)
man = json.load(open(A + '/layers/manifest.json'))
byname = {l['name']: l for l in man['layers']}
src = np.asarray(Image.open(A + '/src/clothed_front_v2.png').convert('RGB')).astype(np.float64)

# ------------------------------------------------------------------ landmarks (front v2)
# auto = measured by code in this folder (see REPORT); hand = read off a 4x gridded crop
LM_FRONT = {
    'iris_R': (776.7, 379.7), 'iris_L': (897.3, 363.9),                  # auto: violet-pixel centroids
    'mouth_corner_R': (815.0, 458.0), 'mouth_corner_L': (868.0, 454.0),  # auto: lip-mask extremes
    'lipline_mid': (841.0, 455.0),                                       # auto: darkest row at x 841
    'chin_bottom': (845.0, 507.0),                                       # auto: first jaw-line pixel below mouth
    'nose_glint': (834.0, 412.0),                                        # auto: brightest px
    'ear_L_top': (984.0, 332.0), 'ear_L_lobe': (957.0, 414.0),           # hand
    'ear_R_rim_top_visible': (690.0, 380.0), 'ear_R_lobe': (737.0, 452.0),  # hand (top third hidden by hair)
    'throat_notch': (837.0, 583.0),                                      # HIM_DETAILS (unchanged area)
    'navel': (838.9, 985.0),                                             # auto: skull barbell centroid
    'waist_R': (734.0, 900.0), 'waist_L': (946.0, 900.0),                # HIM_DETAILS: waist 212 px at y 900
}


def dark_centroid(rgba, thr=70):
    a = rgba[..., 3] / 255.0
    v = rgba[..., :3].mean(2)
    w = a * np.clip((thr - v) / thr, 0, 1)
    ys, xs = np.mgrid[0:rgba.shape[0], 0:rgba.shape[1]]
    return (float((w * xs).sum() / w.sum()), float((w * ys).sum() / w.sum()))


def alpha_centroid(rgba):
    a = rgba[..., 3].astype(np.float64)
    ys, xs = np.mgrid[0:rgba.shape[0], 0:rgba.shape[1]]
    return (float((a * xs).sum() / a.sum()), float((a * ys).sum() / a.sum()))


# ------------------------------------------------------------------ sprites
SPR = {
    'P_VAMP_R': 'vampire_bite_hisright', 'P_VAMP_L': 'vampire_bite_hisleft', 'P_SEPTUM': 'septum_ring',
    'P_BROWBAR': 'brow_barbell_hisleft', 'P_HELIXBALL_L': 'upper_helix_ball_hisleft',
    'P_MIDHOOP_L': 'mid_helix_hoop_hisleft', 'P_LOBE_L': 'lobe_hoop_hisleft', 'P_RIM_R': 'rim_hoop_hisright',
    'P_LOBE_R': 'lobe_hoop_hisright', 'P_NAVEL': 'navel_skull_barbell', 'CHOKER': 'choker_front',
}
sprites = {}
for lname, sname in SPR.items():
    l = byname[lname]
    rgba = np.asarray(Image.open(A + '/' + l['file']))
    x0, y0, x1, y1 = l['bbox']
    m = 2
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    crop = rgba[y0:y1, x0:x1].copy()
    Image.fromarray(crop, 'RGBA').save(f'{K}/sprites/{sname}.png')
    if lname in ('P_VAMP_R', 'P_VAMP_L', 'P_HELIXBALL_L'):
        px, py = dark_centroid(crop)
        pivot_def = 'ball centre (darkness-weighted centroid)'
    elif lname == 'P_BROWBAR':
        px, py = dark_centroid(crop)
        pivot_def = 'midpoint between the two balls (on the brow line)'
    elif lname == 'P_SEPTUM':
        px, py = (crop.shape[1] / 2, 4.0)
        pivot_def = 'top centre of the ring (where it passes through the septum)'
    elif lname == 'P_NAVEL':
        px, py = alpha_centroid(crop)
        pivot_def = 'barbell centre (= navel)'
    elif lname == 'CHOKER':
        px, py = (845 - x0, 540 - y0)
        pivot_def = 'front centre of the top edge'
    else:
        px, py = alpha_centroid(crop)
        pivot_def = 'ring centre (piercing hole is on the ear edge next to it)'
    sprites[sname] = dict(layer=lname, file=f'kit/sprites/{sname}.png', size=[int(crop.shape[1]), int(crop.shape[0])],
                          pivot_in_sprite=[round(px, 2), round(py, 2)], pivot_def=pivot_def,
                          pivot_front_px=[round(x0 + px, 2), round(y0 + py, 2)])


# ------------------------------------------------------------------ frames
def frame(o, a, b, unit=None):
    """origin o, x-axis along a->b; returns (o, ex, ey, unit)."""
    o = np.array(o, float)
    d = np.array(b, float) - np.array(a, float)
    L = np.linalg.norm(d)
    ex = d / L
    ey = np.array([-ex[1], ex[0]])  # rotate +90 deg (image y down -> 'down' when ex points right)
    return o, ex, ey, (unit if unit is not None else L)


def to_local(p, fr):
    o, ex, ey, u = fr
    d = np.array(p, float) - o
    return [round(float(d @ ex / u), 4), round(float(d @ ey / u), 4)]


def from_local(c, fr):
    o, ex, ey, u = fr
    return o + c[0] * u * ex + c[1] * u * ey


F = LM_FRONT
mouth_mid = ((F['mouth_corner_R'][0] + F['mouth_corner_L'][0]) / 2, (F['mouth_corner_R'][1] + F['mouth_corner_L'][1]) / 2)
face_fr = frame(((F['iris_R'][0] + F['iris_L'][0]) / 2, (F['iris_R'][1] + F['iris_L'][1]) / 2), F['iris_R'], F['iris_L'])
hw = np.linalg.norm(np.subtract(F['mouth_corner_L'], F['mouth_corner_R'])) / 2
mouth_fr = frame(mouth_mid, F['mouth_corner_R'], F['mouth_corner_L'], unit=hw)
lip_chin = F['chin_bottom'][1] - F['lipline_mid'][1]
earL_fr = frame(F['ear_L_lobe'], F['ear_L_lobe'], F['ear_L_top'])
earR_fr = frame(F['ear_R_lobe'], F['ear_R_lobe'], F['ear_R_rim_top_visible'])
waist_fr = frame(F['navel'], F['waist_R'], F['waist_L'])

# vampire bites in the mouth frame: s = along the corner line / half-width; t = down / lip-to-chin
vb = {}
for side, sname in (('R', 'vampire_bite_hisright'), ('L', 'vampire_bite_hisleft')):
    p = np.array(sprites[sname]['pivot_front_px'])
    o, ex, ey, u = mouth_fr
    d = p - o
    vb[side] = dict(s=round(float(d @ ex / hw), 3), t=round(float(d @ ey / lip_chin), 3))
s_abs = (abs(vb['R']['s']) + abs(vb['L']['s'])) / 2
t_avg = (vb['R']['t'] + vb['L']['t']) / 2

# profile placement of the near stud from a curved-mouth (dental-arch cylinder) model:
#   corner at angle th_c, stud at th_s with sin th_s = s_abs * sin th_c; arch radius r = k * half-width
#   profile x (from the corner toward the lip front) = (cos th_s - cos th_c) / (1 - cos th_c)
prof = {}
for k in (1.2, 1.4, 2.0):
    thc = math.asin(1 / k)
    ths = math.asin(s_abs / k)
    prof[k] = (math.cos(ths) - math.cos(thc)) / (1 - math.cos(thc))
s_prof = prof[1.4]


def threeq(yaw_deg, k=1.4):
    """3/4 view: fraction along near-corner -> far-corner for near and far stud (cylinder model)."""
    ph = math.radians(yaw_deg)
    thc = math.asin(1 / k)
    ths = math.asin(s_abs / k)
    xs = lambda th: math.sin(th + ph)
    near_c, far_c = xs(-thc), xs(thc)  # near corner is the one turning toward the viewer edge
    f = lambda th: (xs(th) - near_c) / (far_c - near_c)
    return round(f(-ths), 3), round(f(ths), 3)


tq30 = threeq(30)
tq45 = threeq(45)

# ------------------------------------------------------------------ anchor table
anchors = {
    'frames': {
        'face': 'origin = midpoint of the two iris centres; x = his-right iris -> his-left iris; unit = inter-iris distance (IPD). Follows head roll.',
        'mouth': 'origin = midpoint of the mouth corners; x = his-right corner -> his-left corner; s in half-mouth-widths along x; t in lip-line-to-chin distances, perpendicular, down. Moves with the lower lip / expressions.',
        'ear_L': 'origin = his-left earlobe bottom; x = lobe -> top of the ear outline; unit = that length (ear height).',
        'ear_R': 'origin = his-right earlobe bottom; x = lobe -> highest visible rim point (top third hidden by hair in the front); unit = that length.',
        'waist': 'origin = navel; x = his-right waist edge -> his-left waist edge at the narrowest row; unit = waist width.',
        'neck': 'rows along the neck: f = (row - chin_bottom) / (throat_notch - chin_bottom), measured at the front centre line.',
    },
    'front_v2_measured': {},
    'vampire_bite_rule': dict(
        front=f'mirror pair at s = -/+{s_abs:.3f} (measured R {vb["R"]["s"]}, L {vb["L"]["s"]}), t = {t_avg:.3f} (R {vb["R"]["t"]}, L {vb["L"]["t"]}); his-left stud carries the glint, his-right only a dim sheen',
        three_quarter=f'both visible. Along the near-corner -> far-corner line: yaw 30 deg near {tq30[0]}, far {tq30[1]}; yaw 45 deg near {tq45[0]}, far {tq45[1]} (curved-mouth model). Far stud partly behind the lower-lip curve past ~60 deg.',
        profile=f'near stud only. x: from the mouth corner toward the skin outline at the stud row, fraction {s_prof:.2f} (curved-mouth model; range {min(prof.values()):.2f}-{max(prof.values()):.2f} for arch radius 1.2-2.0 half-widths). y: the lower-lip bottom edge at that x, plus the front drop (centre ~5 px below the lip edge at this scale). Iterate x/y twice. Never on the profile outline (that reads as a labret).',
        back='hidden',
        size='scale 1.0: all views share the crown/sole frame. Do NOT scale by the profile lower face (it is ~10% longer than the front: a drift, not a size cue). A ball looks the same from every angle.',
    ),
}
VIEW_RULES = {
    'septum_ring': dict(three_quarter='hangs from the septum on the nose midline; ring seen as an oval narrowing with yaw (width x cos(yaw))',
                        profile='seen edge-on: a short curved bar under the nose tip, front of the nostril, about the same drop below the nose tip as the front (8 px above the upper lip)',
                        back='hidden'),
    'brow_barbell_hisleft': dict(three_quarter='visible when his left side is toward the viewer: same fraction along his left brow (80% inner->tail), balls above/below the brow line',
                                 profile='his-left profile only: on the brow ridge at the same fraction from the brow tail; hidden in his-right profile', back='hidden'),
    'upper_helix_ball_hisleft': dict(three_quarter='ear frame (lobe->top): same coordinates; black glossy ball', profile='his-left profile: ear frame coordinates on the rim top; his-right profile: hidden',
                                     back='visible on the back view at image-LEFT ear (his left): BLACK glossy ball, not silver (open defect in the old back view)'),
    'mid_helix_hoop_hisleft': dict(three_quarter='ear frame', profile='his-left profile: through the outer rim below the helix ball', back='visible on his-left ear rim, hoop seen from behind'),
    'lobe_hoop_hisleft': dict(three_quarter='ear frame, lobe', profile='hangs from the lobe; the long strand hangs IN FRONT of the ear, never through the hoop', back='visible below the ear'),
    'rim_hoop_hisright': dict(three_quarter='ear frame (top third of his right ear stays under hair wisps)', profile='his-right profile only', back='visible on the image-right ear'),
    'lobe_hoop_hisright': dict(three_quarter='ear frame, lobe', profile='his-right profile only', back='visible below the image-right ear'),
    'navel_skull_barbell': dict(three_quarter='horizontal bar across the navel; skull face turns with the belly surface (foreshortened by cos(yaw))',
                                profile='seen edge-on at the belly contour, skull in profile, never facing the viewer (open defect in old his-right)', back='hidden'),
    'choker_front': dict(three_quarter='band at neck fraction f = 0.43 (top) to 0.70 (bottom) between chin bottom and throat notch, front centre; follows the neck cylinder',
                         profile='same f measured along the front of the neck; band rises slightly toward the nape (it sits snug under the jaw)',
                         back='same band height as the front relative to the neck base (C7) - the old views disagree by up to 70 px; pick one neck row for all views'),
    'vampire_bite_hisright': dict(three_quarter='see vampire_bite_rule', profile='see vampire_bite_rule (his-right profile, dim sheen, no glint)', back='hidden'),
    'vampire_bite_hisleft': dict(three_quarter='see vampire_bite_rule', profile='see vampire_bite_rule (his-left profile, glint)', back='hidden'),
}
for sname, sp in sprites.items():
    p = sp['pivot_front_px']
    rec = dict(sprite=sp['file'], pivot=sp['pivot_def'], front_px=p)
    if sname.startswith(('vampire', 'septum', 'brow')):
        rec['face_frame_uv'] = to_local(p, face_fr)
    if sname.startswith('vampire'):
        rec['mouth_frame_st'] = vb['R'] if 'right' in sname else vb['L']
    if sname.endswith('hisleft') and ('helix' in sname or 'lobe' in sname):
        rec['ear_L_frame'] = to_local(p, earL_fr)
        rec['face_frame_uv'] = to_local(p, face_fr)
    if sname.endswith('hisright') and ('rim' in sname or 'lobe' in sname):
        rec['ear_R_frame'] = to_local(p, earR_fr)
        rec['face_frame_uv'] = to_local(p, face_fr)
    if sname.startswith('navel'):
        rec['waist_frame'] = to_local(p, waist_fr)
    if sname.startswith('choker'):
        rec['neck_f_top'] = round((540 - F['chin_bottom'][1]) / (F['throat_notch'][1] - F['chin_bottom'][1]), 3)
        rec['neck_f_bottom'] = round((560 - F['chin_bottom'][1]) / (F['throat_notch'][1] - F['chin_bottom'][1]), 3)
    rec['other_views'] = VIEW_RULES.get(sname, {})
    anchors['front_v2_measured'][sname] = rec
anchors['landmarks_front_v2'] = {k: list(v) for k, v in LM_FRONT.items()}

# ------------------------------------------------------------------ stamping demo on a COPY of v2 his-right
LM_HR = {  # v2 his-right profile (faces image-right); hand-picked on a 4x crop + outline scan
    'mouth_corner': (929.5, 425.0), 'lip_front': (960.0, 423.0), 'chin_bottom': (928.0, 482.0),
    'existing_stud': (935.2, 437.2),
}
LM_HL = {  # v2 his-left profile (faces image-left)
    'mouth_corner': (717.0, 447.5), 'lip_front': (688.0, 445.5), 'chin_bottom': (710.0, 511.0),
    'existing_stud': (706.2, 458.2),
}


def lip_bottom_front(x):
    """front v2: last row of lip colour (R-G >= 45) below the lip line at column x."""
    xi = int(round(x))
    y0 = int(F['lipline_mid'][1]) - 6
    line = y0 + int(np.argmin(src[y0:y0 + 14, xi].mean(1)))   # the dark lip line at this column
    col = src[line + 1:line + 25, xi]
    return line + 1 + lip_run_end(col) + 0.5


def lip_run_end(col):
    """lip = reddish and bright (R-G >= 45, mean >= 150); the shadow under the lip is darker.
    Returns the index of the last row of the first lip run (the lower lip)."""
    ok = ((col[:, 0] - col[:, 1]) >= 45) & (col.mean(1) >= 150)
    idx = np.nonzero(ok)[0]
    # skip the dark lip line itself: take the run that contains the lowest lip rows before a long gap
    end = idx[0]
    for i in idx[1:]:
        if i - end > 2:
            break
        end = i
    return end


# front: how far each stud centre sits below the lower-lip bottom edge (px)
drop = {}
for side, sname in (('R', 'vampire_bite_hisright'), ('L', 'vampire_bite_hisleft')):
    px_, py_ = sprites[sname]['pivot_front_px']
    drop[side] = round(py_ - lip_bottom_front(px_), 2)
DROP = (drop['R'] + drop['L']) / 2


def profile_anchor(lm, fname, faces_right):
    """near vampire bite on a profile: x from the curved-mouth fraction between the mouth corner and the
    skin outline at the stud's row; y = that view's lower-lip bottom edge at x, plus the front's drop."""
    im = np.asarray(Image.open(A + '/src/' + fname).convert('RGB')).astype(int)
    v = im.mean(2); ch = im.max(2) - im.min(2)
    bgm_ = (ch < 14) & (v > 150) & (v < 240)
    c = np.array(lm['mouth_corner'], float)
    y = c[1] + 12
    for _ in range(6):
        row = ~bgm_[int(round(y)), :]
        if faces_right:
            xs = np.nonzero(row[int(c[0]):int(c[0]) + 80])[0]; outline = c[0] + xs.max()
        else:
            xs = np.nonzero(row[int(c[0]) - 80:int(c[0])])[0]; outline = c[0] - 80 + xs.min()
        x = c[0] + s_prof * (outline - c[0])
        colm = im[int(c[1]) + 1:int(c[1]) + 30, int(round(x))].astype(float)
        lipb = c[1] + 1 + lip_run_end(colm) + 0.5
        y = lipb + DROP
    return np.array([x, y]), dict(outline_x_at_row=float(outline), lip_bottom_y=float(lipb))


hr_anchor, hr_dbg = profile_anchor(LM_HR, 'clothed_hisright_v2.png', True)
hl_anchor, hl_dbg = profile_anchor(LM_HL, 'clothed_hisleft_v2.png', False)
scale = 1.0  # all views share the crown/sole frame; the profile lower face is 10% longer (audit), so do not scale by it
shutil.copy(A + '/src/clothed_hisright_v2.png', K + '/demo/hisright_v2_COPY.png')
side = np.asarray(Image.open(K + '/demo/hisright_v2_COPY.png').convert('RGB')).copy()
# 1) erase the model-drawn stud (only needed because the side view is flat, not layered)
em = np.zeros(side.shape[:2], np.uint8)
cv2.circle(em, (int(round(LM_HR['existing_stud'][0])), int(round(LM_HR['existing_stud'][1]))), 6, 255, -1)
erased = cv2.inpaint(side, em, 4, cv2.INPAINT_TELEA)
# 2) stamp the his-right stud sprite at the landmark anchor (sub-pixel affine, premultiplied alpha)
sp = sprites['vampire_bite_hisright']
spr = np.asarray(Image.open(A + '/' + sp['file'])).astype(np.float64)
px, py = sp['pivot_in_sprite']
M = np.array([[scale, 0, hr_anchor[0] - scale * px], [0, scale, hr_anchor[1] - scale * py]])
H, W = side.shape[:2]
pm = spr.copy()
pm[..., :3] *= pm[..., 3:4] / 255.0
warped = cv2.warpAffine(pm, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
al = warped[..., 3:4] / 255.0
stamped = erased.astype(np.float64) * (1 - al) + warped[..., :3]
stamped = np.clip(np.round(stamped), 0, 255).astype(np.uint8)
Image.fromarray(stamped).save(K + '/demo/hisright_v2_vampire_stamped.png')
changed = (np.abs(stamped.astype(int) - side.astype(int)).max(2) > 0)
ys, xs = np.nonzero(changed)
demo_stats = dict(
    view='v2 his-right (copy)', anchor_px=[round(float(hr_anchor[0]), 1), round(float(hr_anchor[1]), 1)],
    existing_stud_px=list(LM_HR['existing_stud']),
    moved_px=round(float(np.hypot(*(hr_anchor - np.array(LM_HR['existing_stud'])))), 1),
    sprite_scale=round(scale, 3), changed_px=int(changed.sum()),
    changed_bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
    hisleft_v2_rule_anchor=[round(float(hl_anchor[0]), 1), round(float(hl_anchor[1]), 1)],
    hisleft_v2_existing=list(LM_HL['existing_stud']),
    hisleft_v2_rule_vs_existing_px=round(float(np.hypot(*(hl_anchor - np.array(LM_HL['existing_stud'])))), 1),
    profile_fraction_used=round(s_prof, 3), drop_below_lower_lip_px=round(DROP, 2), front_drops=drop,
    hisright_debug=hr_dbg, hisleft_debug=hl_dbg,
    existing_profile_fractions=dict(
        hisright_v2=round(float((LM_HR['existing_stud'][0] - LM_HR['mouth_corner'][0]) / (LM_HR['lip_front'][0] - LM_HR['mouth_corner'][0])), 2),
        hisleft_v2=round(float((LM_HL['existing_stud'][0] - LM_HL['mouth_corner'][0]) / (LM_HL['lip_front'][0] - LM_HL['mouth_corner'][0])), 2)),
)
anchors['demo_hisright_v2'] = demo_stats
anchors['landmarks_hisright_v2'] = {k: list(v) for k, v in LM_HR.items()}
anchors['landmarks_hisleft_v2'] = {k: list(v) for k, v in LM_HL.items()}
json.dump(dict(sprites=sprites, anchors=anchors), open(K + '/kit.json', 'w'), indent=1)
print(json.dumps(demo_stats, indent=1))
print('vb', vb, 's_abs', s_abs, 'prof', prof, 'tq30', tq30, 'tq45', tq45)

# before / after sheet (4x crops) + his-left check
def crop4(a, box, mark=None, col=(0, 200, 255)):
    c = Image.fromarray(a).crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
    if mark is not None:
        d = ImageDraw.Draw(c)
        for (mx, my, cc) in mark:
            X, Y = (mx - box[0]) * 4, (my - box[1]) * 4
            d.line([(X - 10, Y), (X - 4, Y)], fill=cc, width=2); d.line([(X + 4, Y), (X + 10, Y)], fill=cc, width=2)
            d.line([(X, Y - 10), (X, Y - 4)], fill=cc, width=2); d.line([(X, Y + 4), (X, Y + 10)], fill=cc, width=2)
    return c

box = (900, 395, 985, 490)
lm_marks = [(LM_HR['mouth_corner'][0], LM_HR['mouth_corner'][1], (0, 120, 255)), (LM_HR['lip_front'][0], LM_HR['lip_front'][1], (0, 120, 255)),
            (LM_HR['chin_bottom'][0], LM_HR['chin_bottom'][1], (0, 120, 255)), (hr_anchor[0], hr_anchor[1], (255, 0, 0))]
tiles = [('1 before: v2 his-right as drawn', crop4(side, box)),
         ('2 landmarks (blue) + rule anchor (red)', crop4(side, box, lm_marks)),
         ('3 after: stud erased, sprite stamped', crop4(stamped, box))]
hl = np.asarray(Image.open(A + '/src/clothed_hisleft_v2.png').convert('RGB'))
boxl = (665, 415, 750, 515)
tiles.append(('4 check: v2 his-left, rule (red) vs drawn', crop4(hl, boxl, [(LM_HL['mouth_corner'][0], LM_HL['mouth_corner'][1], (0, 120, 255)), (LM_HL['lip_front'][0], LM_HL['lip_front'][1], (0, 120, 255)), (hl_anchor[0], hl_anchor[1], (255, 0, 0))])))
fr = Image.fromarray(src.astype(np.uint8)).crop((800, 440, 885, 490)).resize((340, 200), Image.NEAREST)
tiles.insert(0, ('0 source sprites: v2 front studs (4x)', fr))
Wt = sum(t.width for _, t in tiles) + 12 * (len(tiles) + 1)
Ht = max(t.height for _, t in tiles) + 60
S = Image.new('RGB', (Wt, Ht), (255, 255, 255))
d = ImageDraw.Draw(S)
x = 12
for lab, t in tiles:
    S.paste(t, (x, 30)); d.text((x, 10), lab, fill=(0, 0, 0)); x += t.width + 12
d.text((12, Ht - 22), f"Rule: near stud at {s_prof:.2f} of corner->skin outline, {DROP:.1f} px under the lower-lip edge. his-right moved {demo_stats['moved_px']} px; his-left drawn stud is {demo_stats['hisleft_v2_rule_vs_existing_px']} px from the rule. Changed px: {demo_stats['changed_px']} (all inside x{demo_stats['changed_bbox'][0]}-{demo_stats['changed_bbox'][2]}, y{demo_stats['changed_bbox'][1]}-{demo_stats['changed_bbox'][3]}).", fill=(0, 0, 0))
S.save(K + '/demo/vampire_stamp_before_after.png')
