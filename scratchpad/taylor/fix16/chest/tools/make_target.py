#!/usr/bin/env python3
"""make_target.py - target front chest geometry (fix16 chest, Measure step).

Writes measure/target.json, measure/target_overlay_{bare,clothed}.png (3x),
measure/target_overlay_{bare,clothed}_1x.png and measure/guide_front_side.png.
All coordinates are front-image pixels (1696x2528). The image-right breast is
the mirror of the image-left one about x = 800 (x' = 1600 - x).
Usage: python make_target.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import MEASURE, v14, LANDMARKS  # noqa: E402

AX = 800.0


def mirror(pts):
    return [[round(2 * AX - x, 1), y] for x, y in pts]


def r1(pts):
    return [[round(float(x), 1), round(float(y), 1)] for x, y in pts]


# ------------------------------------------------------------------ levels
align = json.load(open(os.path.join(MEASURE, 'align.json')))
meas = json.load(open(os.path.join(MEASURE, 'measurements.json')))
CH = align['transforms']['front']['chest']          # y_side = s*y + t


def side_to_front(ys):
    return (ys - CH['t']) / CH['s']


side = meas['side']
LV_SIDE = dict(top=side['top']['y'], nipple=side['nipple']['y'], hem_top=side['hem_at_front']['top'],
               hem_bottom=side['hem_at_front']['bottom'], fold=side['fold']['y'])
LV = {k: round(side_to_front(v), 1) for k, v in LV_SIDE.items()}
# decisions (see MEASURE.md): nipple kept at v14 / RULES_V15 position (579, within 2 px of
# the side-derived 581); hem band 13 px outer-ink to outer-ink as now; strip 9 px as v14.
TOP = round(LV['top'])                 # 535
NIP = (709.0, 579.0)
FOLD = round(LV['fold'])               # 651
HEM_TOP = round(LV['hem_top'])         # 605
HEM_BOT = round(LV['hem_bottom'])      # 618
STRIP = 9
TAN = HEM_BOT + STRIP                  # 627

# --------------------------------------------------------------- mound
LAT, MED = 654.0, 786.0                # lateral / medial extent of the mound (OG: width 0.72-0.87 x inter-nipple)
CX = (LAT + MED) / 2.0                 # 720
CY = (TOP + FOLD) / 2.0                # 593
A = (MED - LAT) / 2.0                  # 66
B = (FOLD - TOP) / 2.0                 # 58
N_LOW = 2.3                            # superellipse exponent, lower half (fuller lower pole)
N_UP = 1.9                             # upper half (soft, gentle upper slope)


def se(theta, a, b, n):
    """Superellipse point; theta 0 = lateral (smaller x), 90 = bottom, 180 = medial, -90 = top."""
    c, s = np.cos(np.deg2rad(theta)), np.sin(np.deg2rad(theta))
    x = CX - a * np.sign(c) * np.abs(c) ** (2.0 / n)
    y = CY + b * np.sign(s) * np.abs(s) ** (2.0 / n)
    return x, y


def outline():
    pts = []
    for th in np.arange(-180, 180, 3):
        n = N_LOW if th >= 0 else N_UP
        pts.append(se(th, A, B, n))
    return pts


def lower_ink():
    """Inked lower contour: from the armpit junction, down the lateral edge, round the
    lower pole, up to the medial end. Returns points and a width (px, ink core) per point."""
    J = np.array([641.0, 553.0])          # existing junction of torso / arm / breast lines
    # lateral entry: blend from the junction into the superellipse's lateral side at theta = -12
    th0 = -12.0
    P0 = np.array(se(th0, A, B, N_UP))
    pts, wid = [], []
    for u in np.linspace(0, 1, 9)[:-1]:
        # quadratic Bezier J -> ctrl -> P0, ctrl pulls the line out to the lateral side
        ctrl = np.array([650.0, 565.0])
        p = (1 - u) ** 2 * J + 2 * (1 - u) * u * ctrl + u ** 2 * P0
        pts.append(p)
        wid.append(1.8 + 1.0 * u)
    for th in np.arange(th0, 0, 4):
        pts.append(np.array(se(th, A, B, N_UP)))
        wid.append(2.8 + 0.2 * (th - th0) / -th0)
    for th in np.arange(0, 161, 4):
        pts.append(np.array(se(th, A, B, N_LOW)))
        # heaviest at the lower-lateral (shadow side), thinning medially, taper to 0.8
        if th <= 70:
            w = 3.0 + 0.5 * np.sin(np.deg2rad(th * 90 / 70))
        elif th <= 120:
            w = 3.5 - 1.2 * (th - 70) / 50
        else:
            w = 2.3 - 1.5 * (th - 120) / 40
        wid.append(w)
    return [tuple(map(float, p)) for p in pts], [round(float(w), 2) for w in wid]


def hem_curves():
    """Hem band outer top and bottom edges, x 640..800 (left half), symmetric."""
    # anchor points (x, top) - side seam ends kept at v14's position
    xs = np.array([640, 650, 660, 672, 686, 700, 713, 728, 745, 765, 785, 800], float)
    top = np.array([637, 629, 621, 613, 608, 605.5, 605, 605.5, 606.5, 607.5, 608.5, 609], float)
    xx = np.arange(640, 801, 2, dtype=float)
    # monotone-ish smooth interpolation
    from scipy.interpolate import PchipInterpolator
    tt = PchipInterpolator(xs, top)(xx)
    bot = tt + 13.0
    # bottom edge at the side seam: v14 (x 640: ~651)
    return xx, tt, bot


def main():
    ol = outline()
    ink, wid = lower_ink()
    xx, ht, hb = hem_curves()
    strip_low = hb + STRIP
    soft_top = [p for p, th in zip(ol, np.arange(-180, 180, 3)) if th < -12 or th > 160]
    fold = [tuple(map(float, se(th, A, B, N_LOW))) for th in np.arange(20, 161, 4)]
    cast = [(x, y + 11.0) for x, y in fold]          # lower edge of the cast shadow band
    left = dict(
        mound_centre=[CX, CY], semi_axes=[A, B], superellipse_n=dict(lower=N_LOW, upper=N_UP),
        nipple=list(NIP), areola=dict(w=18, h=19, note='keep v14 areola/nipple (DECISIONS E; RULES_V15 5.1)'),
        nipple_size=[7, 8],
        outline_closed=r1(ol),
        lower_contour_ink=dict(points=r1(ink), core_width_px=wid,
                               note='inked, black #140B0E core with 1 px AA like v14; starts at the existing '
                                    'junction (641,553) and tapers out at the medial end'),
        upper_boundary_soft=dict(points=r1(soft_top), note='NO ink: where the mound leaves the chest wall; '
                                 'shading only (gentle upper slope)'),
        fold=dict(points=r1(fold), lowest=[CX, FOLD], note='in a front view the fold lies under the lower-pole '
                  'contour: it is the same drawn line'),
        cast_shadow_below_fold=dict(upper=r1(fold), lower=r1(cast), note='on the ribcage just under the ink, '
                                    'tan shade, soft lower edge'),
        lower_pole_shadow_zone=dict(y_from=TAN, y_to=FOLD, note='tan reveal between the tee-tan line and the fold '
                                    'is in core shadow (the side shows #C2775C-#C6785E here; v14 front is lit #E79E87)'),
    )
    right = dict(
        mound_centre=[2 * AX - CX, CY], semi_axes=[A, B], nipple=[2 * AX - NIP[0], NIP[1]],
        outline_closed=mirror(left['outline_closed']),
        lower_contour_ink=dict(points=mirror(left['lower_contour_ink']['points']),
                               core_width_px=left['lower_contour_ink']['core_width_px']),
        upper_boundary_soft=dict(points=mirror(left['upper_boundary_soft']['points'])),
        fold=dict(points=mirror(left['fold']['points']), lowest=[2 * AX - CX, FOLD]),
        cast_shadow_below_fold=dict(upper=mirror(left['cast_shadow_below_fold']['upper']),
                                    lower=mirror(left['cast_shadow_below_fold']['lower'])),
        lower_pole_shadow_zone=left['lower_pole_shadow_zone'])
    hx = [round(float(x), 1) for x in xx]
    hem = dict(
        top_edge=[[x, round(float(y), 1)] for x, y in zip(hx, ht)] +
                 [[round(2 * AX - x, 1), round(float(y), 1)] for x, y in zip(hx[::-1], ht[::-1])][1:],
        bottom_edge=[[x, round(float(y), 1)] for x, y in zip(hx, hb)] +
                    [[round(2 * AX - x, 1), round(float(y), 1)] for x, y in zip(hx[::-1], hb[::-1])][1:],
        band_px=13, apex_column=[713, HEM_TOP, HEM_BOT],
        note='outer ink edge to outer ink edge, red #C82522-#CB3631 with the v14 ink and mauve rim; arch over each '
             'breast peaking at x 713-720 / 880-887, gentle dip at the centre, side-seam ends unchanged (x 640 / 960)')
    strip = dict(lower_edge=[[x, round(float(y), 1)] for x, y in zip(hx, strip_low)] +
                 [[round(2 * AX - x, 1), round(float(y), 1)] for x, y in zip(hx[::-1], strip_low[::-1])][1:],
                 rows=STRIP, note='pale underbust strip directly under the band; its lower edge is the bare '
                 'tee-tan line (clothed and bare agree). v15 later softens it and tapers it to 4 px between x 770-830.')
    target = dict(
        about='Target front chest (v14 frame, front px). Image-left breast = her right. Mirror about x = 800.',
        alignment=dict(used='front chest transform (align.json): y_side = %.4f*y_front + %.3f' % (CH['s'], CH['t']),
                       side_levels_side_px=LV_SIDE, side_levels_front_px=LV,
                       sensitivity='with the head+shoulder ("upper") transform every level is 15.4 px higher; '
                                   'with crown-sole 8.6 px higher. See MEASURE.md.'),
        levels=dict(breast_top=TOP, nipple=NIP[1], hem_top_at_apex=HEM_TOP, hem_bottom_at_apex=HEM_BOT,
                    bare_tan_line_at_apex=TAN, fold_lowest=FOLD,
                    tolerance_px=dict(breast_top=4, nipple=0, hem=3, tan_line=2, fold=3, widths=3)),
        v14_now=dict(breast_top_soft=545, nipple=579, hem_top_at_apex=600, hem_bottom_at_apex=613,
                     bare_tan_line_at_apex=623, fold_lowest=645, lateral_edge_x=655, medial_ink_end_x='774-790',
                     width=133, hem_peak='x 736-764 (594), medial of the nipple'),
        shape=dict(width=MED - LAT, height=FOLD - TOP, width_over_height=round((MED - LAT) / (FOLD - TOP), 3),
                   upper_pole_fraction=round((NIP[1] - TOP) / (FOLD - TOP), 3),
                   side_upper_pole_fraction=round((LV_SIDE['nipple'] - LV_SIDE['top']) / (LV_SIDE['fold'] - LV_SIDE['top']), 3),
                   nipple_offset_from_mound_centre=[NIP[0] - CX, NIP[1] - CY],
                   gap_between_mounds=2 * (AX - MED), inter_nipple=2 * (AX - NIP[0]),
                   width_over_inter_nipple=round((MED - LAT) / (2 * (AX - NIP[0])), 3),
                   side_projection_px=round(side['projection']['horizontal_at_apex'], 1),
                   side_base_height_px=LV_SIDE['fold'] - LV_SIDE['top']),
        left=left, right=right, hem=hem, strip=strip,
        tee_tan=dict(bare_tan_line='= strip.lower_edge (pale/MED above, tan below)', neck_V='unchanged (outside the mask)',
                     freckles='none on the chest'),
        logo=dict(bbox_v14=[845, 540, 913, 587], rule='keep in place (v15 G7 moves it up and scales it 0.90); '
                  'if the shirt shading under it changes, keep the letters crisp; a warp of <= 2 px to follow the mound is allowed'),
        k5=dict(rule='do NOT add piercings or shirt bumps; keep the nipple at (709,579) / (891,579) so RULES_V15 5.3 '
                'coordinates stay valid'),
        palette=dict(
            ink='#140B0E core, 1 px anti-aliased edge (v14)',
            pale_lit=meas['front']['palette_bare']['pale_mid'], pale_upper=meas['front']['palette_bare']['pale_upper'],
            pale_shade=meas['front']['palette_bare']['pale_lateral_edge'], pale_medial=meas['front']['palette_bare']['pale_medial'],
            areola=meas['front']['palette_bare']['areola'], nipple=meas['front']['palette_bare']['nipple'],
            tan_lit=meas['front']['palette_bare']['tan_reveal'], tan_shade_target='#C67A60 (side lower pole #C6785E / #C2775C)',
            cast_shadow_target='#BA7256 at the ink, fading to rib tan #E3A086 in ~10 px',
            shirt_lit=meas['front']['palette_clothed']['shirt_lit'], shirt_shadow='#A9BACB (spec) / v14 folds #A6A4B3',
            hem_red=meas['front']['palette_clothed']['hem_red'], strip=meas['front']['palette_clothed']['strip']),
        shading=dict(
            light='upper front, as in v14',
            mound='cel shading: lit upper-medial plane, soft core shadow along the lateral rim and the lower pole, '
                  'thin reflected-light band 2-3 px above the lower ink, the blue-grey rim band only on the silhouette '
                  '(not on interior lines)',
            upper_slope='very soft gradient from the chest wall (y ~535) to the apex, no line',
            between='sternum valley between the mounds (x 772-828) slightly darker than the lit planes, no ink'),
    )
    with open(os.path.join(MEASURE, 'target.json'), 'w') as f:
        json.dump(target, f, indent=1)
    render(target, ink, wid, xx, ht, hb, strip_low, ol, soft_top)
    print(json.dumps(dict(levels=target['levels'], shape=target['shape']), indent=1))


# ---------------------------------------------------------------- drawing
def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def draw_target(im, box, sc, target, ink, wid, xx, ht, hb, strip_low, ol, soft_top, now=None):
    x0, y0, x1, y1 = box
    cr = im.crop(box).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.LANCZOS if sc == 1 else Image.NEAREST)
    cr = Image.blend(cr, Image.new('RGB', cr.size, (255, 255, 255)), 0.25)
    d = ImageDraw.Draw(cr)
    T = lambda p: ((p[0] - x0 + 0.5) * sc, (p[1] - y0 + 0.5) * sc)  # noqa: E731
    f = font(9 + 3 * sc)
    lv = target['levels']
    cols = dict(breast_top=(255, 140, 0), nipple=(0, 160, 255), hem_top_at_apex=(0, 170, 0),
                hem_bottom_at_apex=(0, 120, 0), bare_tan_line_at_apex=(200, 0, 200), fold_lowest=(220, 0, 0))
    for k, c in cols.items():
        Y = (lv[k] - y0 + 0.5) * sc
        for X in range(0, cr.width, 12):
            d.line([(X, Y), (X + 6, Y)], fill=c, width=1)
        d.text((4, Y - 7 - 2 * sc), '%s %s' % (k, lv[k]), fill=c, font=f)
    for side_ in (lambda p: p, lambda p: (1600 - p[0], p[1])):
        # soft boundary (dotted orange)
        pts = [T(side_(p)) for p in ol]
        for i in range(0, len(pts) - 1, 2):
            d.line([pts[i], pts[i + 1]], fill=(255, 150, 0), width=1)
        # ink path, width-coded
        P = [T(side_(p)) for p in ink]
        for i in range(len(P) - 1):
            d.line([P[i], P[i + 1]], fill=(230, 0, 30), width=max(1, int(round(wid[i] * sc * 0.6))))
        # nipple + areola
        nx, ny = side_(target['left']['nipple'])
        X, Y = T((nx, ny))
        d.ellipse([X - 9 * sc, Y - 9.5 * sc, X + 9 * sc, Y + 9.5 * sc], outline=(0, 200, 255), width=max(1, sc // 2))
        d.ellipse([X - 3.5 * sc, Y - 4 * sc, X + 3.5 * sc, Y + 4 * sc], outline=(0, 120, 255), width=1)
        cx, cy = side_(target['left']['mound_centre'])
        X, Y = T((cx, cy))
        d.line([(X - 4 * sc, Y), (X + 4 * sc, Y)], fill=(160, 120, 0), width=1)
        d.line([(X, Y - 4 * sc), (X, Y + 4 * sc)], fill=(160, 120, 0), width=1)
        # cast shadow lower edge (purple dashes)
        cs = [T(side_(p)) for p in target['left']['cast_shadow_below_fold']['lower']]
        for i in range(0, len(cs) - 1, 2):
            d.line([cs[i], cs[i + 1]], fill=(120, 0, 200), width=1)
    # hem band and strip edge
    for arr, c in ((ht, (0, 190, 0)), (hb, (0, 110, 0)), (strip_low, (200, 0, 200))):
        P = [T((x, y)) for x, y in zip(xx, arr)] + [T((1600 - x, y)) for x, y in zip(xx[::-1], arr[::-1])]
        d.line(P, fill=c, width=max(1, sc // 2))
    if now is not None:
        for (x, y) in now:
            X, Y = T((x, y))
            d.point((X, Y), fill=(90, 90, 90))
    return cr


def render(target, ink, wid, xx, ht, hb, strip_low, ol, soft_top):
    meas_ = json.load(open(os.path.join(MEASURE, 'measurements.json')))
    nowpts = [(p['x'], p['y']) for p in meas_['front']['outline_now_left']['lower']] + \
             [(p['x'], p['y']) for p in meas_['front']['outline_now_left']['lateral']]
    nowpts += [(1600 - x, y) for x, y in nowpts]
    for kind in ('bare', 'clothed'):
        im = Image.open(v14('front', kind)).convert('RGB')
        o3 = draw_target(im, (620, 500, 980, 690), 3, target, ink, wid, xx, ht, hb, strip_low, ol, soft_top, nowpts)
        o3.save(os.path.join(MEASURE, 'target_overlay_%s.png' % kind))
        o1 = draw_target(im, (560, 440, 1040, 720), 2, target, ink, wid, xx, ht, hb, strip_low, ol, soft_top)
        o1.save(os.path.join(MEASURE, 'target_overlay_%s_2x.png' % kind))
    guide(target)


def guide(target):
    """front | side (aligned by the chest transform) | back (aligned), bare and clothed, with level lines."""
    CHs, CHt = CH['s'], CH['t']
    BU = align['transforms']['back']['upper']
    y0f, y1f = 440, 720
    sc = 2
    panels = []
    for kind in ('bare', 'clothed'):
        fr = Image.open(v14('front', kind)).convert('RGB').crop((560, y0f, 1040, y1f))
        # side: y_side = CHs*y_front + CHt  -> crop side rows mapped from front rows
        si = Image.open(v14('herleft', kind)).convert('RGB')
        sw = 330
        sx0 = 600
        side_p = si.transform((sw, y1f - y0f), Image.AFFINE,
                              (CHs, 0, sx0, 0, CHs, CHs * y0f + CHt), resample=Image.BICUBIC)
        bk = Image.open(v14('back', kind)).convert('RGB')
        # back: y_back = (y_side - t_b)/s_b, y_side = CHs*y_front + CHt
        sb = CHs / BU['s']
        tb = (CHt - BU['t']) / BU['s']
        bx0 = 600
        back_p = bk.transform((480, y1f - y0f), Image.AFFINE, (sb, 0, bx0, 0, sb, sb * y0f + tb), resample=Image.BICUBIC)
        row = [fr, side_p, back_p]
        W = sum(p.width for p in row) + 2 * 6
        P = Image.new('RGB', (W, y1f - y0f), (255, 255, 255))
        x = 0
        for p in row:
            P.paste(p, (x, 0))
            x += p.width + 6
        P = P.resize((P.width * sc, P.height * sc), Image.LANCZOS)
        d = ImageDraw.Draw(P)
        f = font(15)
        lv = target['levels']
        lines = [('notch 490', 490, (90, 90, 90)), ('breast top %d' % lv['breast_top'], lv['breast_top'], (255, 140, 0)),
                 ('nipple %d' % lv['nipple'], lv['nipple'], (0, 150, 255)),
                 ('hem top %d' % lv['hem_top_at_apex'], lv['hem_top_at_apex'], (0, 170, 0)),
                 ('hem bottom %d' % lv['hem_bottom_at_apex'], lv['hem_bottom_at_apex'], (0, 110, 0)),
                 ('tan line %d' % lv['bare_tan_line_at_apex'], lv['bare_tan_line_at_apex'], (200, 0, 200)),
                 ('fold %d' % lv['fold_lowest'], lv['fold_lowest'], (220, 0, 0))]
        for name, y, c in lines:
            Y = (y - y0f + 0.5) * sc
            for X in range(0, P.width, 14):
                d.line([(X, Y), (X + 8, Y)], fill=c, width=1)
            d.text((6, Y - 17), name, fill=c, font=f)
        d.text((sc * 490, 4), 'her-left side, chest transform (front px)', fill=(0, 0, 0), font=f)
        d.text((sc * 826, 4), 'back, aligned (silhouette check)', fill=(0, 0, 0), font=f)
        d.text((sc * 6 + 200, 4), 'front v14 %s' % kind, fill=(0, 0, 0), font=f)
        panels.append(P)
    G = Image.new('RGB', (panels[0].width, sum(p.height for p in panels) + 10), (255, 255, 255))
    G.paste(panels[0], (0, 0))
    G.paste(panels[1], (0, panels[0].height + 10))
    G.save(os.path.join(MEASURE, 'guide_front_side.png'))


if __name__ == '__main__':
    main()
