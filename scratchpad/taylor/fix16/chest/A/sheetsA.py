"""Artist A review sheets.
- compare_{bare,clothed}_3x.png: v14 | A, box x 620-980, y 490-690, 3x nearest (no resampling blur).
- levels_front_side.png: v14 front | A front | her-left side (chest transform y_side = 1.0004*y_front - 5.19),
  bare and clothed rows, 2x, with the target level lines and A's measured levels (work/levels.json).
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MEAS = os.path.join(ROOT, 'fix16', 'chest', 'measure')
CH = json.load(open(os.path.join(MEAS, 'align.json')))['transforms']['front']['chest']
LV = json.load(open(os.path.join(HERE, 'work', 'levels.json')))


def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def v14(view, kind):
    return os.path.join(ROOT, 'fix14', view, '%s_v14.png' % kind)


def mine(kind):
    return os.path.join(HERE, '%s_v16chest.png' % kind)


def compare(kind, box=(620, 490, 980, 690), sc=3):
    x0, y0, x1, y1 = box
    w, h = (x1 - x0) * sc, (y1 - y0) * sc
    P = Image.new('RGB', (2 * w + 12, h + 30), 'white')
    d = ImageDraw.Draw(P)
    f = font(18)
    for i, (lab, p) in enumerate((('v14 front %s' % kind, v14('front', kind)), ('A v16chest %s' % kind, mine(kind)))):
        im = Image.open(p).convert('RGB').crop(box).resize((w, h), Image.NEAREST)
        P.paste(im, (i * (w + 12), 30))
        d.text((i * (w + 12) + 6, 5), '%s   (x %d-%d, y %d-%d, 3x)' % (lab, x0, x1, y0, y1), fill='black', font=f)
    out = os.path.join(HERE, 'compare_%s_3x.png' % kind)
    P.save(out)
    return out


def level_sheet():
    s, t = CH['s'], CH['t']
    y0f, y1f = 480, 700
    sc = 2
    A = LV['A']
    lines = [('breast top 535 (A 535, side 535.2)', 535, (255, 140, 0)),
             ('nipple 579 kept (side 581.2)', 579, (0, 150, 255)),
             ('hem top 605 (A %d, side 605.2)' % A['hem_left']['hem_top'], 605, (0, 170, 0)),
             ('hem bottom 618 (A %d, side 618.2)' % A['hem_left']['hem_bottom'], 618, (0, 110, 0)),
             ('tan line 627 (A %d; side 634.2, strip 9 rows by v15 rule)' % A['hem_left']['bare_tan_from'], 627,
              (200, 0, 200)),
             ('fold 651 (A %d, centroid %.1f, side 651.2)' % (A['outline_left']['lowest_y'],
                                                             A['fold_centroid_left'][0]), 651, (220, 0, 0))]
    rows = []
    for kind in ('bare', 'clothed'):
        f14 = Image.open(v14('front', kind)).convert('RGB').crop((600, y0f, 1000, y1f))
        fA = Image.open(mine(kind)).convert('RGB').crop((600, y0f, 1000, y1f))
        si = Image.open(v14('herleft', kind)).convert('RGB')
        sw, sx0 = 330, 600
        side_p = si.transform((sw, y1f - y0f), Image.AFFINE, (s, 0, sx0, 0, s, s * y0f + t), resample=Image.BICUBIC)
        panels = [f14, fA, side_p]
        W = sum(p.width for p in panels) + 2 * 6
        P = Image.new('RGB', (W, y1f - y0f), 'white')
        x = 0
        for p in panels:
            P.paste(p, (x, 0))
            x += p.width + 6
        P = P.resize((P.width * sc, P.height * sc), Image.NEAREST)
        top = Image.new('RGB', (P.width, 30), 'white')
        R = Image.new('RGB', (P.width, P.height + 30), 'white')
        R.paste(top, (0, 0))
        R.paste(P, (0, 30))
        d = ImageDraw.Draw(R)
        f = font(15)
        for name, y, c in lines:
            Y = 30 + (y - y0f + 0.5) * sc
            for X in range(0, R.width, 14):
                d.line([(X, Y), (X + 8, Y)], fill=c, width=1)
            bb = d.textbbox((812, Y - 18), name, font=f)
            d.rectangle([bb[0] - 2, bb[1] - 1, bb[2] + 2, bb[3] + 1], fill=(255, 255, 255))
            d.text((812, Y - 18), name, fill=c, font=f)
        d.text((6, 6), 'v14 front %s' % kind, fill='black', font=f)
        d.text((sc * 406 + 6, 6), 'A v16chest front %s' % kind, fill='black', font=f)
        d.text((sc * 812 + 6, 6), 'her-left side v14 %s, chest transform (front px)' % kind, fill='black', font=f)
        rows.append(R)
    G = Image.new('RGB', (rows[0].width, rows[0].height * 2 + 12), 'white')
    G.paste(rows[0], (0, 0))
    G.paste(rows[1], (0, rows[0].height + 12))
    out = os.path.join(HERE, 'levels_front_side.png')
    G.save(out)
    return out


if __name__ == '__main__':
    print(compare('bare'), compare('clothed'), level_sheet())
