import sys, json, math
sys.path.insert(0, '.')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rotgrid import rot_image
from data import A, B, V14

U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_three_quarter/'
V14F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/clothed_v14.png'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def F(sz, bold=False): return ImageFont.truetype(FB if bold else FR, sz)

C_HEMT = (0, 230, 255); C_HEMB = (40, 90, 255); C_CURVE = (255, 0, 220); C_NIP = (255, 30, 30)
C_BALL = (255, 150, 0); C_MID = (0, 220, 60); C_MEAS = (255, 255, 255); C_SIL = (255, 235, 0)

def rotA():
    return rot_image(U + '9a2d88df-image.jpg', 25, (1880, 800))

class View:
    """crop (x0,y0,x1,y1) of a source image, scaled by s, pasted at (ox,oy) on a sheet"""
    def __init__(self, im, box, s, ox, oy):
        self.box, self.s, self.ox, self.oy = box, s, ox, oy
        cr = im.crop(box)
        self.im = cr.resize((round(cr.size[0] * s), round(cr.size[1] * s)), Image.LANCZOS)
    def P(self, p):
        return (self.ox + (p[0] - self.box[0]) * self.s, self.oy + (p[1] - self.box[1]) * self.s)
    def paste(self, sheet):
        sheet.paste(self.im, (self.ox, self.oy))

def poly(d, v, pts, col, w=3, dash=False, outline=True):
    q = [v.P(p) for p in pts]
    if outline and not dash:
        d.line(q, fill=(0, 0, 0), width=w + 2, joint='curve')
    if not dash:
        d.line(q, fill=col, width=w, joint='curve')
    else:
        for i in range(len(q) - 1):
            if i % 2 == 0:
                d.line([q[i], q[i + 1]], fill=col, width=w)

def hline(d, v, y, x0, x1, col, w=2, dash=None):
    a = v.P((x0, y)); b = v.P((x1, y))
    if dash:
        x = a[0]
        while x < b[0]:
            d.line([(x, a[1]), (min(x + dash, b[0]), a[1])], fill=col, width=w); x += 2 * dash
    else:
        d.line([a, b], fill=col, width=w)

def vline(d, v, x, y0, y1, col, w=2, dash=8):
    a = v.P((x, y0)); b = v.P((x, y1)); y = a[1]
    while y < b[1]:
        d.line([(a[0], y), (a[0], min(y + dash, b[1]))], fill=col, width=w); y += 2 * dash

def cross(d, v, p, col, r=9, w=3):
    x, y = v.P(p)
    d.line([(x - r, y), (x + r, y)], fill=(0, 0, 0), width=w + 2); d.line([(x, y - r), (x, y + r)], fill=(0, 0, 0), width=w + 2)
    d.line([(x - r, y), (x + r, y)], fill=col, width=w); d.line([(x, y - r), (x, y + r)], fill=col, width=w)

def ell(d, v, p, wh, col, w=2, dash=False):
    x, y = v.P(p); rx = wh[0] * v.s / 2; ry = wh[1] * v.s / 2
    if dash:
        for a0 in range(0, 360, 40):
            d.arc([x - rx, y - ry, x + rx, y + ry], a0, a0 + 20, fill=col, width=w)
    else:
        d.ellipse([x - rx - 1, y - ry - 1, x + rx + 1, y + ry + 1], outline=(0, 0, 0), width=w + 2)
        d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=col, width=w)

def label(d, xy, text, col=(255, 255, 255), sz=17, bold=True, anchor='la', bg=(0, 0, 0, 175)):
    f = F(sz, bold)
    bb = d.textbbox(xy, text, font=f, anchor=anchor)
    d.rectangle([bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3], fill=bg)
    d.text(xy, text, font=f, fill=col, anchor=anchor)
    return bb

def vmeas(d, v, x, y0, y1, text, col=C_MEAS, side='r', sz=16):
    a = v.P((x, y0)); b = v.P((x, y1))
    d.line([a, b], fill=(0, 0, 0), width=4); d.line([a, b], fill=col, width=2)
    for p in (a, b):
        d.line([(p[0] - 6, p[1]), (p[0] + 6, p[1])], fill=(0, 0, 0), width=4)
        d.line([(p[0] - 6, p[1]), (p[0] + 6, p[1])], fill=col, width=2)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if side == 'r':
        label(d, (m[0] + 10, m[1]), text, col, sz, anchor='lm')
    else:
        label(d, (m[0] - 10, m[1]), text, col, sz, anchor='rm')

def hmeas(d, v, y, x0, x1, text, col=C_MEAS, below=True, sz=16):
    a = v.P((x0, y)); b = v.P((x1, y))
    d.line([a, b], fill=(0, 0, 0), width=4); d.line([a, b], fill=col, width=2)
    for p in (a, b):
        d.line([(p[0], p[1] - 6), (p[0], p[1] + 6)], fill=(0, 0, 0), width=4)
        d.line([(p[0], p[1] - 6), (p[0], p[1] + 6)], fill=col, width=2)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    label(d, (m[0], m[1] + (12 if below else -12)), text, col, sz, anchor='mt' if below else 'mb')

def title(d, xy, text, sz=26):
    d.text(xy, text, font=F(sz, True), fill=(20, 20, 20))

def para(d, xy, lines, sz=17, col=(25, 25, 25), lh=None, bold_first=False):
    x, y = xy; lh = lh or int(sz * 1.35)
    for i, t in enumerate(lines):
        d.text((x, y), t, font=F(sz, bold_first and i == 0), fill=col); y += lh
    return y

def legend(d, xy, items, sz=16):
    x, y = xy
    for col, txt in items:
        d.rectangle([x, y + 3, x + 26, y + 15], fill=col, outline=(0, 0, 0))
        d.text((x + 34, y), txt, font=F(sz), fill=(20, 20, 20)); y += int(sz * 1.5)
    return y

def hemA(trace, key, which):
    pts = []
    for dct in trace[key]:
        if dct.get(which) is None: continue
        x = dct['x']
        if key == 'far' and x < 1714: continue
        if key == 'near' and x > 2058: continue
        pts.append((x, dct[which]))
    return pts

def hemB(trace, key, which):
    pts = []
    for dct in trace[key]:
        if dct.get(which) is None: continue
        x = dct['x']
        if key == 'left' and (x < 600 or 610 <= x <= 624): continue
        if key == 'right' and x > 895: continue
        pts.append((x, dct[which]))
    return pts

# ---------------------------------------------------------------- sheet 1: panel A context
def sheet_A_context():
    R = rotA()
    W, H = 1560, 1180
    S = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(S, 'RGBA')
    title(d, (20, 14), 'A. 9a2d88df top-right standing panel (= 0d02bfb4, pixel-identical) - context, rotated 25 deg upright')
    para(d, (20, 50), ['Left: page as drawn (crop x 1380-2459, y 160-1250, scale 0.5). Right: same panel rotated 25 deg CCW about page (1880, 800) = the R25 frame',
                       'used for every A number (scale 0.75). One drawing in three copies: 9a2d88df page (2459 px wide, used), 0d02bfb4 (same pixels, x - 1374),',
                       '05b4bed0 (textless, lower-res, AI-smoothed copy). They are NOT independent evidence.'], sz=16)
    page = Image.open(U + '9a2d88df-image.jpg').convert('RGB')
    v0 = View(page, (1380, 160, 2459, 1250), 0.5, 20, 130); v0.paste(S)
    d.rectangle([v0.P((1680, 640)), v0.P((2100, 940))], outline=(255, 230, 0), width=3)
    label(d, (v0.P((1680, 640))[0], v0.P((1680, 640))[1] - 6), 'bust crop', (255, 230, 0), 15, anchor='lb')
    # tilt line on the page (nipple line)
    d.line([v0.P((1747.1, 699.4)), v0.P((1986.9, 798.0))], fill=C_NIP, width=3)
    label(d, v0.P((1990, 805)), 'nipple line 22 deg', C_NIP, 14, anchor='lt')
    # rotated
    v1 = View(R, (1430, 150, 2330, 1200), 0.75, 600, 130); v1.paste(S)
    hline(d, v1, A['crown'][1], 1700, 2000, (255, 255, 0), 2)
    hline(d, v1, A['chin'][1], 1820, 2060, (255, 255, 0), 2)
    label(d, v1.P((2005, A['crown'][1])), 'crown (page 2093,224)', (255, 255, 0), 15, anchor='lm')
    label(d, v1.P((2065, A['chin'][1])), 'chin (page 2025,623)', (255, 255, 0), 15, anchor='lm')
    label(d, v1.P((1445, 1000)), 'HH = 404 px (crown-chin, page Euclidean)', (255, 255, 255), 15, anchor='lm')
    label(d, v1.P((1445, 1030)), 'eye-chin 170 px (7570699c: 165)', (255, 255, 255), 15, anchor='lm')
    vline(d, v1, A['midline_x'], 690, 1180, C_MID, 3)
    label(d, v1.P((A['midline_x'] - 8, 1170)), 'bust midline x 1868', C_MID, 15, anchor='rb')
    cross(d, v1, A['vtip'], (0, 255, 255), 8); label(d, v1.P((A['vtip'][0] + 10, A['vtip'][1] - 10)), 'V tip +34', (0, 255, 255), 14, anchor='lb')
    cross(d, v1, A['navel'], (0, 255, 255), 8); label(d, v1.P((A['navel'][0] + 12, A['navel'][1])), 'navel: 372 px = 0.92 HH below nipples', (0, 255, 255), 14, anchor='lm')
    cross(d, v1, A['nip_far'], C_NIP); cross(d, v1, A['nip_near'], C_NIP)
    hline(d, v1, 758, 1640, 2200, C_NIP, 2, dash=8)
    label(d, v1.P((2200, 758)), 'nipples', C_NIP, 15, anchor='lm')
    # text column
    x0 = 1290 + 0; y = 140
    # schematic: top-down turn model
    d.rectangle([20, 700, 570, 1160], fill=(255, 255, 255), outline=(120, 120, 120))
    title(d, (34, 708), 'Turn of the bust (top-down sketch)', 19)
    cx, cy = 300, 960; a, b = 150, 95
    th = math.radians(18)
    # torso ellipse rotated by th (front faces image-left / her right)
    pts = []
    for k in range(73):
        t = 2 * math.pi * k / 72; x = a * math.cos(t); z = b * math.sin(t)
        X = x * math.cos(th) - z * math.sin(th); Z = x * math.sin(th) + z * math.cos(th)
        pts.append((cx + X, cy - Z))
    d.line(pts, fill=(60, 60, 60), width=3)
    for sgn in (-1, 1):
        x = sgn * 80; z = b * 0.80
        X = x * math.cos(th) - (z) * math.sin(th); Z = x * math.sin(th) + z * math.cos(th)
        d.ellipse([cx + X - 36, cy - Z - 30, cx + X + 36, cy - Z + 22], outline=(200, 60, 60), width=3)
    # front direction arrow
    fx = -math.sin(th) * 140; fz = math.cos(th) * 140
    d.line([(cx, cy), (cx + fx, cy - fz)], fill=(0, 150, 0), width=3)
    d.text((cx + fx - 70, cy - fz - 26), 'her front', font=F(15, True), fill=(0, 120, 0))
    d.line([(cx, cy), (cx, cy - 150)], fill=(90, 90, 90), width=1)
    d.text((cx + 6, cy - 166), 'camera direction', font=F(14), fill=(90, 90, 90))
    d.text((cx - 20, cy - 120), '18', font=F(15, True), fill=(0, 120, 0))
    d.text((60, cy + 105), 'image-left = FAR side (her right)      image-right = NEAR (her left)', font=F(14), fill=(30, 30, 30))
    para(d, (34, 740), ['Estimated turn 18 deg (range 12-25), torso toward her right;',
                        'head turned the other way. In-plane lean 25 deg.'], sz=15)
    # right text
    tx = 1290; d.rectangle([tx - 10, 130, W - 12, 1160], fill=(255, 255, 255), outline=(120, 120, 120))
    y = para(d, (tx, 140), ['How the turn was read', '',
                            '1. Nipple offsets from the bust',
                            '   midline: far 151, near 108 px',
                            '   -> P*sin(t) = 21.5 px; with a',
                            '   nipple projection P of 0.13-',
                            '   0.21 HH: t = 15-24 deg.',
                            '2. Lowest under-curve points sit',
                            '   18-20 px toward the near side of',
                            '   the nipples (in 7570699c they sit',
                            '   under the nipples): 12-18 deg.',
                            '3. Navel offset between the',
                            '   flanks at the waist: ~15 deg.',
                            '4. Barbell spacing far/near 0.62:',
                            '   26-41 deg (noisy, not used).',
                            '5. V-neck: NOT used. Its tip sits',
                            '   34 px (A) and 40 px (7570699c,',
                            '   frontal bust) to her left of',
                            '   the bust midline in both.', '',
                            'Midline at the bust = centre of',
                            'the gap, hem dip (1850-1858) and',
                            'sternum line (1865-1875).', '',
                            'Camera about chest level or a',
                            'little below: the under-curve',
                            'reads deeper (0.13 HH) than in',
                            '7570699c (0.08 HH).'], sz=15, bold_first=True)
    S.save(OUT + 'sheet1_A_context.png')

# ---------------------------------------------------------------- sheet 2: panel A bust annotated
def sheet_A_bust():
    R = rotA()
    tr = json.load(open('trace_A.json'))
    box = (1680, 690, 2080, 872); s = 3
    W = 1560; H = 60 + 2 * (int((box[3] - box[1]) * s) + 20) + 300
    S = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(S, 'RGBA')
    title(d, (20, 14), 'A bust, R25 frame (page rotated 25 deg), crop x 1680-2080, y 690-872, 3x. Top raw, bottom annotated.', 21)
    vr = View(R, box, s, 160, 52); vr.paste(S)
    va = View(R, box, s, 160, 52 + int((box[3] - box[1]) * s) + 20); va.paste(S)
    v = va
    # hem
    for key in ('far', 'near'):
        poly(d, v, hemA(tr, key, 'hem_top'), C_HEMT, 2)
        poly(d, v, hemA(tr, key, 'hem_bot'), C_HEMB, 2)
    # curves
    poly(d, v, A['near_curve'], C_CURVE, 3)
    poly(d, v, A['far_curve'], C_CURVE, 3)
    poly(d, v, A['far_curve_uninked'], C_CURVE, 2, dash=True)
    poly(d, v, A['far_sil_upper'], C_SIL, 3)
    poly(d, v, [p for p in A['flank_far'] if p[1] <= 870], C_SIL, 2, dash=True)
    # bumps
    ell(d, v, A['nip_far'], A['bump_far_size'], C_NIP); ell(d, v, A['nip_near'], A['bump_near_size'], C_NIP)
    for b in A['balls_far'] + A['balls_near']: ell(d, v, b, (12, 12), C_BALL)
    cross(d, v, A['nip_far'], C_NIP, 6, 2); cross(d, v, A['nip_near'], C_NIP, 6, 2)
    vline(d, v, A['midline_x'], 692, 870, C_MID, 3)
    # measurements near breast
    vmeas(d, v, 2063, A['nip_near'][1], 780, 'hem top 28', sz=15)
    vmeas(d, v, 2072, 795, 847, 'exposed 51', sz=15)
    vmeas(d, v, 1958, A['nip_near'][1], 847, 'nipple to crease 95', side='l', sz=15)
    hmeas(d, v, 864, 1900, 2052, 'lune chord 152 (0.38 HH)', sz=15)
    # far
    vmeas(d, v, 1692, A['nip_far'][1], 789, 'hem top 24', side='l', sz=15)
    vmeas(d, v, 1755, 797, 851, 'exposed 54', sz=15)
    hmeas(d, v, 700, A['nip_far'][0], A['nip_near'][0], 'nipple to nipple 258 px = 0.64 HH (turned 18 deg)', below=False, sz=15)
    hmeas(d, v, 818, 1835, 1900, 'gap 65+-10', below=True, sz=14)
    label(d, v.P((1868, 870)), 'bust midline 1868', C_MID, 14, anchor='mb')
    label(d, v.P((1850, 808)), 'hem V-dip 11 px', C_HEMB, 13, anchor='mt')
    label(d, v.P((1700, 742)), 'far-breast silhouette', C_SIL, 14, anchor='rm')
    # legend and notes
    y0 = 52 + 2 * (int((box[3] - box[1]) * s) + 20) + 6
    legend(d, (20, y0), [(C_HEMT, 'hem: upper outer ink edge (auto-traced per column)'),
                          (C_HEMB, 'hem: lower outer ink edge (band 14-15 px incl. ink; red core 10-11)'),
                          (C_CURVE, 'under-curve ink (solid = inked, dashed = shading edge only, far medial end)'),
                          (C_SIL, 'far-breast silhouette (shirt-covered upper slope + bare lower pole), flank dashed'),
                          (C_NIP, 'nipple bump (outline = bump size; cross = centre)'),
                          (C_BALL, 'barbell ball bumps'),
                          (C_MID, 'bust midline')], sz=15)
    para(d, (760, y0), ['Near breast (her left): bumps -29 / 0 / +30 px, balls 6-7 px lower than',
                        'the nipple; bump bottoms 12-15 px above the hem top.',
                        'Hem flat over each breast (795), 11 px V-dip at the centre (806),',
                        'drops 21 px at the near side as it wraps the torso.',
                        'Lowest crease point 20 px lateral of the nipple, 63 % along the',
                        'chord; depth below chord 39 px; crease ink dark brown, 2-4 px,',
                        'in three tapered strokes. Far breast: bold black silhouette',
                        '(5-7 px), medial under-curve not inked (shading edge only).',
                        'All numbers in R25 px; 1 HH = 404 px.'], sz=15)
    S.save(OUT + 'sheet2_A_bust_annotated.png')

# ---------------------------------------------------------------- sheet 3: 7570699c bust annotated
def sheet_B_bust():
    im = Image.open(U + '7570699c-image.png').convert('RGB')
    tr = json.load(open('trace_B.json'))
    box = (575, 650, 965, 808); s = 3
    W = 1480; H = 60 + 2 * (int((box[3] - box[1]) * s) + 20) + 300
    S = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(S, 'RGBA')
    title(d, (20, 14), '7570699c bust (file px), crop x 575-965, y 650-808, 3x. Near-front: bust turn about 0 deg. Top raw, bottom annotated.', 20)
    vr = View(im, box, s, 120, 52); vr.paste(S)
    v = View(im, box, s, 120, 52 + int((box[3] - box[1]) * s) + 20); v.paste(S)
    for key in ('left', 'right'):
        poly(d, v, hemB(tr, key, 'hem_top'), C_HEMT, 2)
        poly(d, v, hemB(tr, key, 'hem_bot'), C_HEMB, 2)
    poly(d, v, B['right_curve'], C_CURVE, 3); poly(d, v, B['right_curve_hidden'], C_CURVE, 2, dash=True)
    poly(d, v, B['left_curve'], C_CURVE, 3)
    ell(d, v, B['nip_R'], B['bump_size'], C_NIP); cross(d, v, B['nip_R'], C_NIP, 6, 2)
    ell(d, v, B['nip_L_inferred'], B['bump_size'], C_NIP, dash=True)
    label(d, v.P((630, 684)), 'left nipple hidden by hair: inferred x 630', C_NIP, 13, anchor='mb')
    for b in B['balls_R'] + [B['ball_L_inner']]: ell(d, v, b, (14, 13), C_BALL)
    vline(d, v, B['midline_x'], 652, 806, C_MID, 3)
    pt = v.P((B['vtip'][0], 650)); d.line([(pt[0], pt[1]), (pt[0], pt[1] + 22)], fill=(0, 0, 0), width=5); d.line([(pt[0], pt[1]), (pt[0], pt[1] + 22)], fill=(0, 255, 255), width=3)
    label(d, (pt[0] + 8, pt[1] + 12), 'V-neck tip x 780 (above crop, y 632): +40', (0, 255, 255), 13, anchor='lm')
    vmeas(d, v, 905, B['nip_R'][1], 724, 'hem top 18', sz=15)
    vmeas(d, v, 912, 737, 769, 'exposed 32', sz=15)
    vmeas(d, v, 830, B['nip_R'][1], 769, '63', side='l', sz=15)
    hmeas(d, v, 790, 775, 900, 'lune chord 125+-8 (0.30 HH)', sz=15)
    hmeas(d, v, 745, 703, 775, 'gap 72', below=True, sz=14)
    hmeas(d, v, 668, 630, B['nip_R'][0], 'nipple to nipple 219 +-7 = 0.53 HH', below=False, sz=15)
    hmeas(d, v, 800, 740, 940, '', sz=12)
    label(d, v.P((935, 800)), 'torso half-width 200', C_MEAS, 13, anchor='rb')
    label(d, v.P((740, 806)), 'bust midline 740', C_MID, 14, anchor='mb')
    y0 = 52 + 2 * (int((box[3] - box[1]) * s) + 20) + 6
    legend(d, (20, y0), [(C_HEMT, 'hem: upper outer ink edge (auto-traced)'),
                          (C_HEMB, 'hem: lower outer ink edge (band 13-14 px incl. ink)'),
                          (C_CURVE, 'under-curve ink (dashed = behind the hair strand)'),
                          (C_NIP, 'nipple bump 27.5 x 25 px (dashed = inferred)'),
                          (C_BALL, 'ball bumps 15 x 14 px'),
                          (C_MID, 'bust midline (hem dip, gap centre, ball and low-point symmetry)')], sz=15)
    para(d, (760, y0), ['Midline proof: inner balls 660 / 818.6 (mid 739), lowest',
                        'crease points 638 / 844 (mid 741), hem dip apex 740.',
                        'Right breast: bumps -31 / 0 / +27 px, balls 3 and 11 px lower;',
                        'bump bottoms only 4-6 px above the hem top.',
                        'Lowest crease point under the nipple (-5 px), 55 % along',
                        'the chord; crease ink near-black red-brown, 2 px, tapers to 1.',
                        'Hem nearly straight: 5 px centre dip after the 2.3 deg tilt.',
                        'Face centre 786 and shoulders 807 sit 46-67 px to her left of',
                        'the bust midline. 1 HH = 410 px (crown 73, chin 483).'], sz=15)
    S.save(OUT + 'sheet3_7570699c_bust_annotated.png')

# ---------------------------------------------------------------- sheet 4: common-scale comparison
def sheet_compare():
    R = rotA(); Bim = Image.open(U + '7570699c-image.png').convert('RGB'); Vim = Image.open(V14F).convert('RGB')
    # each at HH 333, nipple aligned; window: midline-40 .. midline+230, nipple-70 .. nipple+110 (333-scale px)
    k = 2  # display factor
    cols = [('A near breast (her left), R25', R, 333 / A['HH'], A['midline_x'], A['nip_near'],
             dict(ht=780, hb=795, low=847, med=1900, lat=2052)),
            ('7570699c right breast (her left)', Bim, 333 / B['HH'], B['midline_x'], B['nip_R'],
             dict(ht=724, hb=737, low=769, med=775, lat=900)),
            ('OUR v14 front, image-right breast (rejected look)', Vim, 333 / V14['HH'], V14['midline_x'], V14['nip'],
             dict(ht=600, hb=613, low=645, med=810, lat=942))]
    pw = int(270 * k); ph = int(180 * k)
    W = 30 + 3 * (pw + 24); H = 120 + ph + 380
    S = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(S, 'RGBA')
    title(d, (20, 12), 'Same scale (1 HH = 333 px, our front scale), nipple centres aligned, shown at 2x. Bust midline at the left edge + 40 px.', 19)
    para(d, (20, 44), ['Lines: red = nipple centre level, cyan = hem top, blue = hem bottom, magenta = lowest crease point, green = bust midline,',
                       'yellow ticks = medial and lateral ends of the visible under-curve. Numbers in 333-scale px.'], sz=15)
    rows = []
    for i, (name, im, sc, mx, nip, L) in enumerate(cols):
        ox = 20 + i * (pw + 24); oy = 110
        x0 = mx - 40 / sc; y0 = nip[1] - 70 / sc
        box = (round(x0), round(y0), round(x0 + 270 / sc), round(y0 + 180 / sc))
        v = View(im, box, sc * k, ox, oy); v.paste(S)
        xa, xb = box[0], box[2]
        for yy, col in ((nip[1], C_NIP), (L['ht'], C_HEMT), (L['hb'], C_HEMB), (L['low'], C_CURVE)):
            hline(d, v, yy, xa, xb, col, 2, dash=6)
        vline(d, v, mx, box[1], box[3], C_MID, 3, dash=6)
        for xx in (L['med'], L['lat']):
            p = v.P((xx, L['hb'] + 2)); d.line([(p[0], p[1]), (p[0], p[1] + 26)], fill=(0, 0, 0), width=5); d.line([(p[0], p[1]), (p[0], p[1] + 26)], fill=C_SIL, width=3)
        d.text((ox, oy + ph + 8), name, font=F(16, True), fill=(20, 20, 20))
        f = lambda px: px * sc
        r = dict(name=name, hem_top=f(L['ht'] - nip[1]), hem_bot=f(L['hb'] - nip[1]), low=f(L['low'] - nip[1]),
                 exposed=f(L['low'] - L['hb']), medial=f(L['med'] - mx), lateral=f(L['lat'] - mx), chord=f(L['lat'] - L['med']),
                 nip_off=f(nip[0] - mx), low_dx=None)
        rows.append(r)
        yy = oy + ph + 34
        for t in [f"nipple from midline {r['nip_off']:.0f}",
                  f"hem top / bottom below nipple {r['hem_top']:.0f} / {r['hem_bot']:.0f}",
                  f"lowest crease below nipple {r['low']:.0f}",
                  f"exposed below hem {r['exposed']:.0f}",
                  f"medial end from midline {r['medial']:.0f}  (gap = 2x)",
                  f"lateral end from midline {r['lateral']:.0f}",
                  f"visible lune chord {r['chord']:.0f}"]:
            d.text((ox, yy), t, font=F(15), fill=(20, 20, 20)); yy += 22
    notes = ['Reading the comparison (details in STUDY.md):',
             '- A is turned 18 deg: its near nipple sits closer to the midline and its lateral end is pushed out; read A for depth and shape, 7570699c for front spacing.',
             '- v14 levels (nipple, hem, crease) are inside or near the originals range. What differs most: v14 under-curves reach 10-26 px from the midline (originals 26-29),',
             '  so the gap at the hem is 20-28 px instead of 53-59; v14 has a faint 1 px crease, no medial contour, a cream strip across the whole hem, and its hem falls 20 px',
             '  within 40 px lateral of the nipple (wraps each breast) where the originals fall 7-10 px. v14 centre dip 7 px is inside the originals 4-9.',
             '- The originals show a bold round U lune with an inked steep medial side, a clear gap, a straight hem with a small dip, and three bumps right above the hem.']
    para(d, (20, H - 150), notes, sz=15)
    S.save(OUT + 'sheet4_common_scale_vs_v14.png')
    return rows

# ---------------------------------------------------------------- sheet 5: colours
def sheet_colours():
    C = json.load(open('colours.json'))
    order = ['A_abdomen_lit', 'A_sternum_gap', 'A_near_band_just_under_hem', 'A_far_underboob_highlight', 'A_near_underboob_highlight',
             'A_near_underboob_mid_lateral', 'A_near_underboob_medial_shadow', 'A_far_underboob_shadow', 'A_near_rim_above_crease',
             'A_near_crease_ink', 'A_below_crease_ribs', 'A_shirt_shade_far_top', 'A_hem_red', 'A_nipple_bump_highlight_near',
             'B_sternum_gap', 'B_right_band_just_under_hem', 'B_right_underboob_mid', 'B_right_underboob_near_crease', 'B_left_underboob',
             'B_right_crease_ink', 'B_below_crease_ribs', 'B_shirt_white', 'B_hem_red', 'B_nipple_bump_core']
    W, H = 1240, 90 + 13 * 64 + 60
    S = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(S)
    title(d, (20, 14), 'Colours sampled on the originals (median RGB of the box; A boxes in the R25 frame, nearest-neighbour rotation)', 19)
    for i, k in enumerate(order):
        c = C[k]; rgb = tuple(c['median_rgb']); col = i // 13; row = i % 13
        x = 20 + col * 610; y = 60 + row * 64
        d.rectangle([x, y, x + 90, y + 52], fill=rgb, outline=(0, 0, 0))
        box = c.get('box_rot25') or c.get('box')
        d.text((x + 102, y + 2), k.replace('_', ' '), font=F(15, True), fill=(20, 20, 20))
        d.text((x + 102, y + 24), '#%02X%02X%02X  rgb%s  box %s' % (rgb + (rgb, box)), font=F(13), fill=(40, 40, 40))
    d.text((20, H - 50), 'Underboob skin = the same tan family as the abdomen (not pale). The 9-10 px pale band hugs the hem on the breasts only (1-3 px in the gap).', font=F(15), fill=(20, 20, 20))
    S.save(OUT + 'sheet5_colours.png')

if __name__ == '__main__':
    which = sys.argv[1:] or ['1', '2', '3', '4', '5']
    if '1' in which: sheet_A_context()
    if '2' in which: sheet_A_bust()
    if '3' in which: sheet_B_bust()
    if '4' in which: print(json.dumps(sheet_compare(), indent=1))
    if '5' in which: sheet_colours()
