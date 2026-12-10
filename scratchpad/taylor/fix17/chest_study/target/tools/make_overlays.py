"""Overlays: the fix17 rev-2 chest target over our current v14 art, 1x and 2x, labelled."""
import os
from PIL import Image, ImageDraw
import draw17 as D

OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/target/overlays'
os.makedirs(OUT, exist_ok=True)

BOX = {'front': (540, 480, 1060, 700), 'herleft': (590, 480, 900, 850)}

LEGEND = {
    'front_clothed': [(D.HEM, 'green: red hem, top and bottom edge (straight across; top 14.5 px under the nipples; 12 px band)'),
                      (D.BREAST, 'pink: under-curve to ink (dotted = the line fades out); dashed = breast shape under the shirt'),
                      (D.TAN, 'blue dashed: tan 50 % line, hem bottom + 9 (+4 between the breasts); soft fade by default'),
                      (D.K5, 'orange: piercing bumps on the shirt (approved rule, three per breast)'),
                      (D.LOGO, 'yellow dashed: logo box after the decided move')],
    'front_bare': [(D.HEM, 'green dashed: where the shirt hem ends (bottom edge)'),
                   (D.BREAST, 'pink: breast outline (solid = ink, dashed = soft shading only, + = lowest point)'),
                   (D.TAN, 'blue dashed: tan 50 % line (hem bottom + 9 / + 4), soft fade by default'),
                   (D.K5, 'orange: barbell balls (approved rule)')],
    'herleft_clothed': [(D.HEM, 'green: hem top, bottom and front edge (tucked under the tip, 1 px outside the skin)'),
                        (D.BREAST, 'pink: default P3 - shirt/skin contour, fold (+), crease, stomach line 14 px back'),
                        (D.TAN, 'blue dashed: tan 50 % line (hem bottom + 9), soft fade by default'),
                        (D.K5, 'orange: nipple knob and near ball bump (approved rule)'),
                        (D.OPT, 'grey dashed: option P1 (stomach left as now; not recommended)'),
                        (D.OPT2, 'teal dotted: option P2 (whole bust 12 px forward; moves the nipple)')],
    'herleft_bare': [(D.HEM, 'green dashed: where the shirt hem ends'),
                     (D.BREAST, 'pink: default P3 - breast contour, fold (+), crease, stomach line 14 px back'),
                     (D.TAN, 'blue dashed: tan 50 % line (hem bottom + 9)'),
                     (D.K5, 'orange: near barbell ball (approved rule)'),
                     (D.OPT, 'grey dashed: option P1 (stomach left as now; not recommended)'),
                     (D.OPT2, 'teal dotted: option P2 (whole bust 12 px forward; moves the nipple)')],
}
TITLE = {
    'front_clothed': 'FRONT clothed (v14 underneath) + chest target rev 2',
    'front_bare': 'FRONT bare (v14 underneath) + chest target rev 2',
    'herleft_clothed': 'HER-LEFT side clothed (v14 underneath) + chest target rev 2',
    'herleft_bare': 'HER-LEFT side bare (v14 underneath) + chest target rev 2',
}


def wrap_lines(d, txt, f, width):
    words, line, out = txt.split(), '', []
    for wd in words:
        t = (line + ' ' + wd).strip()
        if d.textlength(t, font=f) > width and line:
            out.append(line)
            line = wd
        else:
            line = t
    if line:
        out.append(line)
    return out


def make(view, s):
    kind = view.split('_')[0]
    bare = view.endswith('bare')
    box = BOX[kind]
    im = D.crop_scaled(view, box, s, fade=0.3)
    pp = D.Painter(im, box, s)
    w = 2 if s < 2 else 3
    if kind == 'front':
        D.front_target(pp, bare, w=w, labels=(s >= 2), sz=15)
    else:
        D.herleft_target(pp, bare, w=w, labels=(s >= 2), sz=14)
    fsz = 15 if s < 2 else 17
    W = max(im.width, 900 if s >= 2 else 620)
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    f = D.font(fsz)
    rows = []
    for col, txt in LEGEND[view]:
        for i, ln in enumerate(wrap_lines(tmp, txt, f, W - 50)):
            rows.append((col if i == 0 else None, ln))
    title_lines = wrap_lines(tmp, TITLE[view] + f'  ({s:g}x; crop x {box[0]}-{box[2]}, y {box[1]}-{box[3]})',
                             D.font(fsz + 1, True), W - 16)
    head_h = 8 + len(title_lines) * (fsz + 6) + len(rows) * (fsz + 6) + 10
    canvas = Image.new('RGB', (W, head_h + im.height), (255, 255, 255))
    canvas.paste(im, (0, head_h))
    d = ImageDraw.Draw(canvas)
    y = 6
    for ln in title_lines:
        d.text((8, y), ln, font=D.font(fsz + 1, True), fill=(0, 0, 0))
        y += fsz + 6
    for col, ln in rows:
        if col is not None:
            d.rectangle([8, y + 3, 30, y + fsz - 1], fill=col, outline=(0, 0, 0))
        d.text((38, y), ln, font=f, fill=(0, 0, 0))
        y += fsz + 6
    name = f'{OUT}/overlay_{view}_{s:g}x.png'
    canvas.save(name, optimize=True)
    return name


if __name__ == '__main__':
    for v in ('front_clothed', 'front_bare', 'herleft_clothed', 'herleft_bare'):
        for s in (1, 2):
            print(make(v, s))
