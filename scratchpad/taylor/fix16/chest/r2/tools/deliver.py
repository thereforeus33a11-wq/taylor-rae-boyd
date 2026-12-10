#!/usr/bin/env python3
"""deliver.py - build the review sheets for the fix16 chest and copy the outputs to fix16/chest/.
Sheets: compare_3x (clothed and bare, v14 | v16chest), levels_front_side (aligned with the side),
band_6x (hem band and tan line, v14 | v16chest), gestalt 1x and 1.5x (v14 | new | side, Lanczos),
upper_pole_stretch (luma 175-215 stretched to 0-255, v14 | new, 4x)."""
import json, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.abspath(os.path.join(HERE, '..'))
OUT = os.path.abspath(os.path.join(FD, '..'))           # fix16/chest
ROOT = os.path.abspath(os.path.join(OUT, '..', '..'))   # taylor
F14 = os.path.join(ROOT, 'fix14', 'front'); S14 = os.path.join(ROOT, 'fix14', 'herleft')


def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def ld(p):
    return np.asarray(Image.open(p).convert('RGB'))


def zoom(a, box, s, resample=Image.NEAREST):
    x0, y0, x1, y1 = box
    im = Image.fromarray(a[y0:y1, x0:x1])
    return im.resize((int(round((x1 - x0) * s)), int(round((y1 - y0) * s))), resample)


def grid(rows, titles, row_labels, out, gap=12, head=28, left=0, note=None):
    """rows: list of lists of PIL images (same size within a column)."""
    f = font(16)
    cw = [max(r[c].width for r in rows) for c in range(len(rows[0]))]
    rh = [max(im.height for im in r) for r in rows]
    W = left + sum(cw) + gap * (len(cw) - 1)
    H = head + sum(rh) + (head + 0) * (len(rows) - 1) + (26 if note else 4)
    P = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(P)
    y = head
    for ri, r in enumerate(rows):
        x = left
        for ci, im in enumerate(r):
            P.paste(im, (x, y))
            d.text((x + 4, y - head + 6), '%s - %s' % (titles[ci], row_labels[ri]), fill='black', font=f)
            x += cw[ci] + gap
        y += rh[ri] + head
    if note:
        d.text((4, H - 22), note, fill=(70, 70, 70), font=font(14))
    P.save(out)
    print('wrote', os.path.relpath(out, OUT), P.size)


def main():
    new = {k: ld(os.path.join(FD, '%s_v16chest.png' % k)) for k in ('clothed', 'bare')}
    old = {k: ld(os.path.join(F14, '%s_v14.png' % k)) for k in ('clothed', 'bare')}
    side = {k: ld(os.path.join(S14, '%s_v14.png' % k)) for k in ('clothed', 'bare')}
    chk = json.load(open(os.path.join(FD, 'work', 'check.json')))
    # 1. compare 3x, both breasts, clothed and bare rows
    box = (620, 490, 980, 690)
    grid([[zoom(old[k], box, 3), zoom(new[k], box, 3)] for k in ('clothed', 'bare')],
         ['front v14', 'front v16chest'], ['clothed', 'bare'], os.path.join(OUT, 'compare_3x_v14_v16chest.png'),
         note='front px x 620-980, y 490-690, 3x nearest. Head, neck, hair and logo untouched.')
    for k in ('bare', 'clothed'):      # PICK.md names these two in final/
        grid([[zoom(old[k], box, 3), zoom(new[k], box, 3)]], ['front v14', 'front v16chest'], [k],
             os.path.join(FD, 'compare_%s_3x.png' % k), note='front px x 620-980, y 490-690, 3x nearest.')
    # 1b. round 2: v14 | round 1 | round 2, 3x, clothed and bare
    r1 = {k: ld(os.path.join(OUT, 'final', '%s_v16chest.png' % k)) for k in ('clothed', 'bare')}
    grid([[zoom(old[k], box, 3), zoom(r1[k], box, 3), zoom(new[k], box, 3)] for k in ('clothed', 'bare')],
         ['front v14', 'round 1', 'round 2'], ['clothed', 'bare'], os.path.join(OUT, 'compare_3x_v14_r1_r2.png'),
         note='front px x 620-980, y 490-690, 3x nearest. Round 1 = final/*_v16chest.png. Round 2 = the delivered files.')
    for sc, tag in ((1.0, '1x'), (1.5, '1p5x')):
        fb = (560, 440, 1040, 720)
        grid([[zoom(old[k], fb, sc, Image.LANCZOS), zoom(r1[k], fb, sc, Image.LANCZOS), zoom(new[k], fb, sc, Image.LANCZOS)]
              for k in ('clothed', 'bare')], ['front v14', 'round 1', 'round 2'], ['clothed', 'bare'],
             os.path.join(OUT, 'gestalt_%s_r1_r2.png' % tag), note='%sx Lanczos.' % sc)
    # 2. levels sheet: v14 | v16chest | side (rows shifted by the chest transform), clothed and bare
    levels_sheet(new, old, side, chk, os.path.join(OUT, 'levels_front_side_v16chest.png'))
    # 3. band 6x: left breast hem band and tan line
    bb = (662, 582, 802, 638)
    grid([[zoom(old[k], bb, 6), zoom(new[k], bb, 6)] for k in ('clothed', 'bare')],
         ['front v14', 'front v16chest'], ['clothed', 'bare'], os.path.join(OUT, 'band_6x_v14_v16chest.png'),
         note='x 662-802, y 582-638 at 6x nearest: hem band (C renderer), bright line, tan line, lower-pole ink.')
    # 4. gestalt 1x and 1.5x with the side view (Lanczos, as a viewer shows it)
    for sc, tag in ((1.0, '1x'), (1.5, '1p5x')):
        fb = (560, 440, 1040, 720); sb = (520, 435, 1000, 715)
        rows = []
        for k in ('clothed', 'bare'):
            rows.append([zoom(old[k], fb, sc, Image.LANCZOS), zoom(new[k], fb, sc, Image.LANCZOS),
                         zoom(side[k], sb, sc, Image.LANCZOS)])
        grid(rows, ['front v14', 'front v16chest', 'side v14 (rows -5)'], ['clothed', 'bare'],
             os.path.join(OUT, 'gestalt_%s_v16chest.png' % tag),
             note='%sx Lanczos. Side rows shifted by the chest transform (y_front = y_side + 5.187).' % sc)
    # 5. upper pole, contrast stretched
    ub = (640, 500, 800, 600)
    def stretch(a):
        Y = a.astype(float) @ [.299, .587, .114]
        g = (np.clip((Y - 175) / 40.0, 0, 1) * 255).astype(np.uint8)
        return np.stack([g] * 3, -1)
    grid([[zoom(stretch(old['bare']), ub, 4), zoom(stretch(new['bare']), ub, 4)]],
         ['front v14', 'front v16chest'], ['bare, luma 175-215 stretched'], os.path.join(OUT, 'upper_pole_stretch_v16chest.png'),
         note='x 640-800, y 500-600 at 4x. Max luma step along columns y 505-545: %s.' %
              max(chk['upper_pole_max_step'].values()))
    # masks and images
    for k in ('clothed', 'bare'):
        shutil.copyfile(os.path.join(FD, '%s_v16chest.png' % k), os.path.join(OUT, '%s_v16chest.png' % k))
    shutil.copyfile(os.path.join(FD, 'mask.png'), os.path.join(OUT, 'mask_v16chest.png'))
    for k in ('mask_bare', 'mask_clothed'):
        shutil.copyfile(os.path.join(FD, k + '.png'), os.path.join(OUT, k + '_v16chest.png'))
    for k in ('bare', 'clothed'):
        shutil.copyfile(os.path.join(FD, 'work', 'qg_%s.json' % k), os.path.join(OUT, 'qgate_%s_v16chest.json' % k))
    shutil.copyfile(os.path.join(FD, 'work', 'check.json'), os.path.join(OUT, 'check_v16chest.json'))
    # round 2 fallback without the new shirt shadow (SHADE=0), same bare
    if os.path.exists(os.path.join(FD, 'clothed_v16chest_shade0.png')):
        shutil.copyfile(os.path.join(FD, 'clothed_v16chest_shade0.png'), os.path.join(OUT, 'clothed_v16chest_shade0.png'))
    print('copied outputs')


def levels_sheet(new, old, side, chk, out):
    S = 3; FY0, FY1 = 505, 680; FX0, FX1 = 620, 980; SX0, SX1 = 540, 760; SHIFT = 5
    LV = [(535, 'breast top 535 (side 530)', (40, 120, 220)), (579, 'nipple 579 (side 576)', (200, 60, 160)),
          (605, 'hem top 605 (side 600)', (220, 40, 40)), (618, 'hem bottom 618 (side 613)', (220, 120, 0)),
          (627, 'tan 627 (side 629->634; 9px strip)', (0, 150, 90)), (651, 'fold 651 (side 646)', (90, 40, 200))]
    lf = chk['left']
    meas = {535: chk['visible_top']['709'], 579: lf['nipple'][1], 605: lf['hem_top'], 618: lf['hem_bottom'],
            627: lf['tan_line'], 651: lf['fold']}
    f, fb = font(15), font(18)
    blocks = []
    for k in ('clothed', 'bare'):
        pv = zoom(old[k], (FX0, FY0, FX1, FY1), S); pf = zoom(new[k], (FX0, FY0, FX1, FY1), S)
        ps = zoom(side[k], (SX0, FY0 - SHIFT, SX1, FY1 - SHIFT), S)
        gap, ml, top = 12, 420, 34
        W = ml + pv.width + gap + pf.width + gap + ps.width + 10; H = top + pf.height + 8
        im = Image.new('RGB', (W, H), 'white'); xs = [ml, ml + pv.width + gap, ml + pv.width + gap + pf.width + gap]
        for p, x in zip((pv, pf, ps), xs):
            im.paste(p, (x, top))
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((xs[0], 8), 'front v14 (%s)' % k, fill='black', font=fb)
        d.text((xs[1], 8), 'front v16chest (%s)' % k, fill='black', font=fb)
        d.text((xs[2], 8), 'side her-left v14, rows +5', fill='black', font=fb)
        for y, lab, col in LV:
            yy = top + int(round((y - FY0 + 0.5) * S))
            for x, pw in zip(xs, (pv.width, pf.width, ps.width)):
                d.line([(x, yy), (x + pw, yy)], fill=col + (190,), width=1)
            m = meas[y]
            d.text((8, yy - 9), '%s | new %.1f' % (lab, m), fill=col, font=f)
            # measured level on the new panel at the left apex column (x 709): short thick tick
            ym = top + int(round((m - FY0 + 0.5) * S)); xm = xs[1] + (709 - FX0) * S
            d.line([(xm - 18, ym), (xm + 18, ym)], fill=col + (255,), width=3)
        blocks.append(im)
    W = max(b.width for b in blocks); H = sum(b.height for b in blocks) + 40
    P = Image.new('RGB', (W, H), 'white'); y = 0
    for b in blocks:
        P.paste(b, (0, y)); y += b.height
    ImageDraw.Draw(P).text((8, H - 30), 'Thin lines: targets (measure/target.json, side mapped y_f = y_s + 5.187). Thick ticks at x 709: '
                           'measured on v16chest. Width %.1f (outline %.1f; target 132 +-3). Top to fold %.1f (116 +-4).' %
                           (chk['width'], chk['width_outline']['width'], chk['top_to_fold']), fill=(60, 60, 60), font=f)
    P.save(out)
    print('wrote', os.path.relpath(out, OUT), P.size)


if __name__ == '__main__':
    main()
