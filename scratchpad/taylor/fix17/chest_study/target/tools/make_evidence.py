"""Evidence sheet for the user (rev 2): originals | ours now | target lines over ours | PAINTED previews next to the
originals (front, options, side). Readable at 1x, under 2400 px wide."""
from PIL import Image, ImageDraw
import draw17 as D
import mock17 as M
import geom17 as G

U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT = ('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/'
       'chest_study/target/evidence_sheet.png')
S = 1.25                 # every tile shows her at head height 333 x 1.25 = 416 px
OW, OH = 550, 400
FW, HW = 600, 375
W = 2360
M_ = 24
GAPX = 16


def orig_tile(path, HH, box_c, tw, th, nip_y_frac=0.38, rotate=None, ybox=None, fill=(235, 235, 235)):
    k = S * 333.0 / HH
    sw, sh = tw / k, th / k
    im = Image.open(path).convert('RGB')
    if rotate is not None:
        ang, cx, cy = rotate
        sub = im.crop((cx - 700, cy - 700, cx + 700, cy + 700)).rotate(ang, center=(700, 700),
                                                                       resample=Image.BICUBIC)
        im = sub
        box_c = (box_c[0] - (cx - 700), box_c[1] - (cy - 700))
    x0 = box_c[0] - sw / 2
    y0 = box_c[1] - nip_y_frac * sh if ybox is None else ybox
    pad = 1200
    bg = Image.new('RGB', (im.width + 2 * pad, im.height + 2 * pad), fill)
    bg.paste(im, (pad, pad))
    crop = bg.crop((int(round(x0)) + pad, int(round(y0)) + pad, int(round(x0 + sw)) + pad, int(round(y0 + sh)) + pad))
    return crop.resize((tw, th), Image.LANCZOS)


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


def img_tile(img, cx, ny, tw, th, nip_y_frac):
    """crop one of our full-frame images (HH 333) around (cx, ny) and scale by S."""
    sw, sh = tw / S, th / S
    x0, y0 = cx - sw / 2, ny - nip_y_frac * sh
    return img.crop((int(round(x0)), int(round(y0)), int(round(x0 + sw)), int(round(y0 + sh)))).resize(
        (tw, th), Image.LANCZOS)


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
        ('Sitting (58a6821a)', orig_tile(U + '58a6821a-image.png', 335, (712, 505), OW, OH),
         'Hem just under the nipples; the near breast is a full round U closed into the hem. (Turned view: the hem '
         'arches over the near breast.)'),
        ('On the bike (6df88b20)', orig_tile(U + '6df88b20-image.png', 275, (585, 505), OW, OH),
         'Piercing bumps sit right on the hem. Skin shows between the two breasts under the hem.'),
        ('Standing (9a2d88df = 0d02bfb4), levelled', orig_tile(U + '9a2d88df-image.jpg', 404, (1846, 758), OW, OH,
                                                             rotate=(25, 1880, 800)),
         'Same drawing in both files. Round lower halves; the far breast sticks out past her stomach.'),
        ('Most front-on (7570699c)', orig_tile(U + '7570699c-image.png', 410, (740, 703), OW, OH, ybox=437),
         'Straight hem with a tiny dip in the middle, just under the bumps; two closed round U shapes.'),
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
    notes2 = ['The hem dips in the middle and drops steeply at the sides; the lower curves stop short of the hem in '
              'the middle, so the two breasts run together.',
              'The shirt flares forward at the hem; the stomach sticks out about as far as the nipple.',
              'Square outer corner and flat bottom; no line on the inner side.',
              'The stomach is 3 px further forward than the nipple tip.']
    notes3 = ['Hem straight across, 5.5 px higher at the nipples and 15-24 px higher at the sides; each breast a round '
              'U closed into the hem; 3 bumps each, sitting on the hem.',
              'Hem tucked under the tip; lower half rounds back to the fold; stomach line 14 px further back (P3).',
              'Round U, inked on the inner side too; tan line follows the new hem.',
              'Same heights as the front; the bust now sticks out past the stomach.']

    # painted previews
    TW, TH, NYF = 440, 300, 0.30
    fc = M.front('clothed')
    fb = M.front('bare')
    v14c = Image.open(D.SRC['front_clothed']).convert('RGB')
    o = lambda n: U + n
    tiles4 = [
        ('Your drawing: most front-on (7570699c)', orig_tile(o('7570699c-image.png'), 410, (740, 706), TW, TH, NYF)),
        ('Your drawing: on the bike (6df88b20)', orig_tile(o('6df88b20-image.png'), 275, (582, 505), TW, TH, NYF)),
        ('Your drawing: sitting (58a6821a)', orig_tile(o('58a6821a-image.png'), 335, (697, 505), TW, TH, NYF)),
        ('TARGET painted (default)', img_tile(fc, 800, 579, TW, TH, NYF)),
        ('TARGET painted, bare (default)', img_tile(fb, 800, 579, TW, TH, NYF)),
    ]
    tiles5 = [
        ('Q1 option C: crisp edge, medium tan', img_tile(M.front('clothed', tan='crisp'), 800, 579, TW, TH, NYF)),
        ('Q1 option C+: crisp, light as yours', img_tile(M.front('clothed', tan='crispplus'), 800, 579, TW, TH, NYF)),
        ('Q3 option: side bumps follow the curve', img_tile(M.front('clothed', balls='curve'), 800, 579, TW, TH, NYF)),
        ('Q4 option: faint shirt shading', img_tile(M.front('clothed', crescent=True), 800, 579, TW, TH, NYF)),
        ('Ours now (v14), for comparison', img_tile(v14c, 800, 579, TW, TH, NYF)),
    ]
    SW_, SH_, SNY = 360, 440, 0.24
    tiles6 = [
        ('Your drawing (9a2d88df)', orig_tile(o('9a2d88df-image.jpg'), 404, (1762, 742), SW_, SH_, SNY,
                                                        rotate=(25, 1880, 800))),
        ('P3 (default): stomach back', img_tile(M.side('clothed', 'P3'), 740, 576, SW_, SH_, SNY)),
        ('P3, bare', img_tile(M.side('bare', 'P3'), 740, 576, SW_, SH_, SNY)),
        ('P2: bust 12 px forward', img_tile(M.side('clothed', 'P2'), 740, 576, SW_, SH_, SNY)),
        ('P1: stomach as now', img_tile(M.side('clothed', 'P1'), 740, 576, SW_, SH_, SNY)),
    ]
    notes6 = ['The far breast (left edge) sticks out well past her stomach line below it.',
              'Recommended. Nipple stays put; the stomach line moves 14 px back. Bust leads the stomach by 11-15 px.',
              'The bare side with P3: round lower half, tan line follows the new hem.',
              'Also works, but moves the nipple 12 px forward (breaks the keep-the-nipple rule).',
              'Not recommended: the bust sticks out no further than the stomach. Still unlike your drawings.']

    H = 4400
    sheet = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    text(d, (M_, 16), "Taylor's chest, revision 2: your drawings, ours now, the target, and a rough painted preview",
         34, True)
    wrap(d, (M_, 62), 'Every picture is scaled so her head is the same size (about 416 px tall). Row 1: your original '
         'drawings, untouched. Row 2: our current turnaround art. Row 3: the target drawn as lines over our art (art '
         'faded). Rows 4-6: a ROUGH paint of the target (not final art) beside your drawings, with the nipples on the '
         'same height (white ticks), so you can judge whether it reads as her.', 20, W - 2 * M_, fill=(40, 40, 40))
    y = 150

    def row(title, tiles, widths, notes=None, h=OH, ticks=None):
        nonlocal y
        text(d, (M_, y), title, 26, True, fill=(150, 0, 0) if 'Your' in title else (0, 40, 120))
        y += 40
        x = M_
        maxcap = 0
        for i, t in enumerate(tiles):
            lab, im = t[0], t[1]
            text(d, (x, y), lab, 19, True)
            sheet.paste(im, (x, y + 30))
            d.rectangle([x - 1, y + 29, x + im.width, y + 30 + im.height], outline=(120, 120, 120))
            if ticks is not None:
                ty = y + 30 + int(ticks * im.height)
                d.line([(x, ty), (x + 14, ty)], fill=(255, 255, 255), width=3)
                d.line([(x + im.width - 14, ty), (x + im.width, ty)], fill=(255, 255, 255), width=3)
            cap = t[2] if len(t) > 2 else (notes[i] if notes else '')
            if cap:
                yy = wrap(d, (x, y + 36 + im.height), cap, 17, im.width - 4, fill=(30, 30, 30))
                maxcap = max(maxcap, yy - (y + 36 + im.height))
            x += widths[i] + GAPX
        y += 30 + h + max(maxcap, 0) + 30

    row('1. Your originals', tiles1, [OW] * 4)
    row('2. Ours now (v14; the rejected chest is not shown)', tiles2, [FW, HW, FW, HW], notes2)
    row('3. Target lines over ours', tiles3, [FW, HW, FW, HW], notes3)
    row('4. Rough paint of the target next to your drawings (front)', tiles4, [TW] * 5, h=TH, ticks=NYF)
    row('5. The front options you can choose (same rough paint)', tiles5, [TW] * 5, h=TH, ticks=NYF)
    row('6. Side view: your standing drawing and the three side options (rough paint)', tiles6, [SW_] * 5, notes6,
        h=SH_)

    leg = [(D.HEM, 'Green (row 3): where the red hem sits (top and bottom edge). Dashed on the bare art = where the '
                   'shirt ends.'),
           (D.BREAST, 'Pink: the breast outline to draw. Solid = inked line, dashed = soft shape only, dotted gap = '
                      'the line fades out there, + = lowest point. Side view: also the stomach line for P3.'),
           (D.TAN, 'Blue dashed: the middle of the tan fade under the hem. With the soft fade (default) there is no '
                   'visible edge there; with option C or C+ it becomes a crisp edge.'),
           (D.K5, 'Orange: the piercing bumps on the shirt / the barbell balls (the rule you approved).'),
           (D.LOGO, 'Yellow dashed: where the logo moves (already decided), so it sits above the bumps as in your art.')]
    for col, s in leg:
        d.rectangle([M_, y + 4, M_ + 26, y + 20], fill=col, outline=(0, 0, 0))
        y2 = wrap(d, (M_ + 36, y), s, 19, W - 2 * M_ - 40)
        y = max(y + 30, y2 + 4)
    y += 10
    text(d, (M_, y), 'What changes, in plain words', 24, True, fill=(0, 40, 120))
    y += 36
    for s in ['Front hem: straight across both breasts with only a 3 px dip in the middle. At the nipples it moves up '
              'only 5.5 px (top edge 599 to 593.5), so the bumps now sit right on it. The bigger change is at the '
              'sides: our hem drops away steeply (top edge 612 at 30 px outside the nipple); the new one stays almost '
              'level and is 15 px higher there and up to 24 px higher by the arms. The band gets about 3 px thinner '
              '(15 to 12 px).',
              'Each breast becomes a round U that closes up into the hem on the inner side, with a 56 px gap of skin '
              'between them, as in every one of your drawings. Our current lower curves stop 18 px short of the hem in '
              'the middle, so the two breasts run together. About 37 px of underside shows below the hem at the '
              'nipple (now 31-33).',
              'The lower curve is a thin dark red-brown line that tapers and fades out in one spot, with a narrow '
              'shadow just above it. Not a thick black line or a dark band.',
              'Side view: the shirt tucks under the tip instead of flaring out; the lower half rounds back to the fold; '
              'the top near the nipple is a little fuller. To make the bust stick out past the stomach as in your '
              'drawings, we recommend pulling the stomach line back 14 px (P3). Front and side use the same heights.']:
        y = wrap(d, (M_ + 18, y), '- ' + s, 19, W - 2 * M_ - 30)
        y += 4
    y += 8
    text(d, (M_, y), 'Questions for you', 24, True, fill=(150, 0, 0))
    y += 36
    for s in ['1. Under the crop top your drawings show a crisp, LIGHT strip (about 9 px), then tan. Our rule (your earlier '
              'picks: medium tan under the T-shirt, soft T-shirt lines) fades softly from medium tan to tan. Choose: '
              'S = keep the soft fade (default, row 4); C = crisp edge, strip in the medium tan you chose for skin '
              'under the shirt; C+ = crisp edge AND the strip painted as light as in your drawings in the clothed '
              'picture (a different colour, not just a different edge; the bare picture keeps medium tan so the strip '
              'is never lighter than the skin the shirt covers).',
              '2. Side view (row 6): in our side view the stomach sticks out as far as the nipple; in your drawings the '
              'bust clearly sticks out past it. P3 (recommended) pulls the stomach line back 14 px and keeps the '
              'nipple where it is; P2 moves the whole bust 12 px forward instead; P1 leaves it, which still does not '
              'look like your drawings.',
              '3. The two small bumps beside each nipple bump: keep them level (the rule you approved), or let them '
              'follow the curve as in your front-on drawing (inner one about 2 px lower, outer one 9 px lower so it '
              'touches the hem)?',
              '4. Your sitting, bike and standing drawings show a light grey shadow on the shirt that follows each '
              'breast. The front-on drawing shows plain white. Add a faint version (row 5, fourth picture) or keep '
              'the shirt plain white?']:
        y = wrap(d, (M_ + 18, y), s, 19, W - 2 * M_ - 30)
        y += 6
    sheet = sheet.crop((0, 0, W, y + 20))
    sheet.save(OUT, optimize=True)
    print(OUT, sheet.size)


if __name__ == '__main__':
    main()
