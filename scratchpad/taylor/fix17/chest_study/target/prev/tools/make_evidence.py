"""Evidence sheet for the user: originals | ours now | target over ours. Readable at 1x, < 2400 px wide."""
from PIL import Image, ImageDraw
import draw17 as D

U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT = ('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/'
       'chest_study/target/evidence_sheet.png')
S = 1.25                 # every tile shows her at head height 333 x 1.25 = 416 px
OW, OH = 550, 400        # original tiles
FW, HW, TH = 600, 375, 400
W = 2300
M = 24
GAPX = 16


def orig_tile(path, HH, box_c, nip_y_frac=0.38, rotate=None, ybox=None):
    k = S * 333.0 / HH
    sw, sh = OW / k, OH / k
    im = Image.open(path).convert('RGB')
    if rotate is not None:
        ang, cx, cy = rotate
        sub = im.crop((cx - 700, cy - 700, cx + 700, cy + 700)).rotate(ang, center=(700, 700),
                                                                       resample=Image.BICUBIC)
        im = sub
        box_c = (box_c[0] - (cx - 700), box_c[1] - (cy - 700))
    x0 = box_c[0] - sw / 2
    y0 = box_c[1] - nip_y_frac * sh if ybox is None else ybox
    crop = im.crop((int(round(x0)), int(round(y0)), int(round(x0 + sw)), int(round(y0 + sh))))
    return crop.resize((OW, OH), Image.LANCZOS)


def our_tile(view, box, w_px, target=False):
    im = D.crop_scaled(view, box, S, fade=0.38 if target else 0.0)
    if target:
        pp = D.Painter(im, box, S)
        if view.startswith('front'):
            D.front_target(pp, view.endswith('bare'), w=3, labels=False, logo=True)
        else:
            D.herleft_target(pp, view.endswith('bare'), w=3, labels=False, option=False)
    assert im.width == w_px, (view, im.width, w_px)
    return im


def text(d, xy, s, sz, bold=False, fill=(0, 0, 0), anchor='la'):
    d.text(xy, s, font=D.font(sz, bold), fill=fill, anchor=anchor)


def wrap(d, xy, s, sz, width, bold=False, fill=(0, 0, 0), lh=1.3):
    f = D.font(sz, bold)
    words, line, y = s.split(), '', xy[1]
    for wd in words:
        t = (line + ' ' + wd).strip()
        if d.textlength(t, font=f) > width and line:
            d.text((xy[0], y), line, font=f, fill=fill)
            y += int(sz * lh)
            line = wd
        else:
            line = t
    if line:
        d.text((xy[0], y), line, font=f, fill=fill)
        y += int(sz * lh)
    return y


def main():
    tiles1 = [
        ('Sitting (58a6821a)', orig_tile(U + '58a6821a-image.png', 335, (712, 505)),
         'Hem crosses just under the nipples. The near breast is a full round U that closes up into the hem.'),
        ('On the bike (6df88b20)', orig_tile(U + '6df88b20-image.png', 275, (585, 505)),
         'Piercing bumps sit right on the hem. Skin shows between the two breasts under the hem.'),
        ('Standing (9a2d88df = 0d02bfb4), levelled', orig_tile(U + '9a2d88df-image.jpg', 404, (1846, 758),
                                                             rotate=(25, 1880, 800)),
         'Same drawing in both files. Round lower halves; the hem runs straight across both breasts.'),
        ('Most front-on (7570699c)', orig_tile(U + '7570699c-image.png', 410, (740, 703), ybox=437),
         'Straight hem with a tiny dip in the middle; two closed round U shapes with a skin gap.'),
    ]
    fbox = (560, 435, 1040, 755)
    hbox = (590, 435, 890, 755)
    tiles2 = [('Front, clothed (now)', our_tile('front_clothed', fbox, FW)),
              ('Side, clothed (now)', our_tile('herleft_clothed', hbox, HW)),
              ('Front, bare (now)', our_tile('front_bare', fbox, FW)),
              ('Side, bare (now)', our_tile('herleft_bare', hbox, HW))]
    tiles3 = [('Front, clothed: target lines', our_tile('front_clothed', fbox, FW, True)),
              ('Side, clothed: target lines', our_tile('herleft_clothed', hbox, HW, True)),
              ('Front, bare: target lines', our_tile('front_bare', fbox, FW, True)),
              ('Side, bare: target lines', our_tile('herleft_bare', hbox, HW, True))]
    notes2 = ['The hem arches over each breast and drops at the sides; the lower curves stop short of the hem in the middle.',
              'The bust is a straight slope with a flat front; the shirt flares forward at the hem.',
              'Square outer corner and flat bottom; no line on the inner side.',
              'Belly sticks out as far as the nipple.']
    notes3 = ['Straight hem just under the nipples; each breast a round U closed into the hem; 3 bumps each.',
              'Rounder tip; hem tucked under it; lower half rounds back 27 px to the fold.',
              'Round U, inked on the inner side too; tan line follows the new hem.',
              'Same heights as the front: hem, fold and tan line.']

    H = 2800
    sheet = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    text(d, (M, 16), "Taylor's chest: what your drawings show, what ours shows, and the target", 34, True)
    wrap(d, (M, 62), 'Every picture is scaled so her head is the same size (about 416 px tall). Top row: your '
         'original drawings, untouched. Middle row: our current turnaround art. Bottom row: the target drawn over our '
         'art (art faded so the lines show). Nothing has been redrawn yet.', 20, W - 2 * M, fill=(40, 40, 40))
    y = 128

    def row(title, tiles, widths, notes=None, h=OH):
        nonlocal y
        text(d, (M, y), title, 26, True, fill=(150, 0, 0) if 'Your' in title else (0, 40, 120))
        y += 40
        x = M
        for i, t in enumerate(tiles):
            lab, im = t[0], t[1]
            text(d, (x, y), lab, 20, True)
            sheet.paste(im, (x, y + 30))
            d.rectangle([x - 1, y + 29, x + im.width, y + 30 + im.height], outline=(120, 120, 120))
            cap = t[2] if len(t) > 2 else (notes[i] if notes else '')
            if cap:
                wrap(d, (x, y + 36 + im.height), cap, 17, im.width - 4, fill=(30, 30, 30))
            x += widths[i] + GAPX
        y += 30 + h + 62

    row('1. Your originals', tiles1, [OW] * 4)
    row('2. Ours now (v14; the rejected new chest is not shown)', tiles2, [FW, HW, FW, HW], notes2)
    row('3. Target lines over ours', tiles3, [FW, HW, FW, HW], notes3)

    # legend
    leg = [(D.HEM, 'Green: where the red hem sits (top and bottom edge). Dashed on the bare art = where the shirt ends.'),
           (D.BREAST, 'Pink: the breast outline to draw. Solid = inked line, dashed = soft shape only, dotted gap = '
                      'the line fades out there, + = lowest point.'),
           (D.TAN, 'Blue dashed: where the light strip under the hem ends and the tan starts.'),
           (D.K5, 'Orange: the piercing bumps on the shirt / the barbell balls (unchanged from the rule you approved).'),
           (D.LOGO, 'Yellow dashed: where the logo moves (already decided), so it sits above the bumps as in your art.')]
    for col, s in leg:
        d.rectangle([M, y + 4, M + 26, y + 20], fill=col, outline=(0, 0, 0))
        wrap(d, (M + 36, y), s, 19, W - 2 * M - 40)
        y += 30
    y += 10
    text(d, (M, y), 'What changes, in plain words', 24, True, fill=(0, 40, 120))
    y += 36
    for s in ['The hem runs straight across both breasts, just under the nipples, with only a tiny dip in the middle. '
              'It no longer arches over each breast or drops away at the sides.',
              'Each breast becomes a round U that closes up into the hem on the inner side, leaving a gap of skin '
              'between them (56 px), as in every one of your drawings. The size stays about the same.',
              'The lower curve is a thin dark red-brown line that tapers and fades out in one spot, with a narrow '
              'shadow just above it and a soft lit area in the middle. Not a thick black line or a dark band.',
              'Side view: the shirt tucks under the tip instead of flaring out; the lower half rounds back to the fold; '
              'the top near the nipple is a little fuller. Front and side use the same heights.']:
        y = wrap(d, (M + 18, y), '- ' + s, 19, W - 2 * M - 30)
        y += 4
    y += 8
    text(d, (M, y), 'Questions for you', 24, True, fill=(150, 0, 0))
    y += 36
    for s in ['1. Your drawings show a crisp light strip (about 9 px) right under the crop top, then full tan. The rule '
              'we follow now (your earlier pick of soft T-shirt lines) fades it softly instead. Crisp like the '
              'drawings, or keep the soft fade?',
              '2. In our side view her stomach sticks out as far as her nipple; in your drawings the bust clearly '
              'sticks out past the stomach. Leave it, move the side-view bust about 12 px forward, or pull the '
              'stomach line back in the later outline pass?',
              '3. In three of your five drawings the two small piercing bumps sit a few pixels lower than the nipple '
              'bump (following the curve). Keep all three level (current rule) or drop the side ones 3 px?']:
        y = wrap(d, (M + 18, y), s, 19, W - 2 * M - 30)
        y += 4
    sheet = sheet.crop((0, 0, W, y + 20))
    sheet.save(OUT)
    print(OUT, sheet.size)


if __name__ == '__main__':
    main()
