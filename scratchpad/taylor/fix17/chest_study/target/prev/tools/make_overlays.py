"""Overlays: the fix17 chest target over our current v14 art, 1x and 2x, labelled."""
import os
from PIL import Image, ImageDraw
import draw17 as D

OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/target/overlays'
os.makedirs(OUT, exist_ok=True)

BOX = {'front': (520, 470, 1080, 720), 'herleft': (590, 470, 900, 790)}

LEGEND = {
    'front_clothed': [(D.HEM, 'green: hem top and bottom edge (straight across, 12 px band)'),
                      (D.BREAST, 'pink: under-curve to ink (dotted = lost line); dashed = shape under the shirt'),
                      (D.TAN, 'blue dashed: lower edge of the pale strip under the hem'),
                      (D.K5, 'orange: piercing bumps on the shirt (G2 = B, unchanged)'),
                      (D.LOGO, 'yellow dashed: logo box after the decided G7 move')],
    'front_bare': [(D.HEM, 'green dashed: where the shirt hem ends (bottom edge)'),
                   (D.BREAST, 'pink: breast outline (solid = ink, dashed = soft shading only, + = lowest point)'),
                   (D.TAN, 'blue dashed: tan line 50 % point (hem bottom + 9 / + 4)'),
                   (D.K5, 'orange: barbell balls (G2 = B, unchanged)')],
    'herleft_clothed': [(D.HEM, 'green: hem top, bottom and front edge (tucked under the tip)'),
                        (D.BREAST, 'pink: shirt/skin contour, fold (+), crease, ribs below'),
                        (D.TAN, 'blue dashed: lower edge of the pale strip'),
                        (D.K5, 'orange: nipple knob and near ball bump (unchanged rule)'),
                        (D.OPT, 'grey dashed: OPTION P2, whole bust 12 px forward (user decision)')],
    'herleft_bare': [(D.HEM, 'green dashed: where the shirt hem ends'),
                     (D.BREAST, 'pink: breast contour, fold (+), crease, ribs below'),
                     (D.TAN, 'blue dashed: tan line 50 % point (hem bottom + 9)'),
                     (D.K5, 'orange: near barbell ball (unchanged rule)'),
                     (D.OPT, 'grey dashed: OPTION P2, whole bust 12 px forward (user decision)')],
}
TITLE = {
    'front_clothed': 'FRONT clothed (v14 underneath) + chest target',
    'front_bare': 'FRONT bare (v14 underneath) + chest target',
    'herleft_clothed': 'HER-LEFT side clothed (v14 underneath) + chest target',
    'herleft_bare': 'HER-LEFT side bare (v14 underneath) + chest target',
}


def make(view, s):
    kind = view.split('_')[0]
    bare = view.endswith('bare')
    box = BOX[kind]
    im = D.crop_scaled(view, box, s)
    pp = D.Painter(im, box, s)
    w = 2 if s < 2 else 3
    if kind == 'front':
        D.front_target(pp, bare, w=w, labels=(s >= 2), sz=15)
    else:
        D.herleft_target(pp, bare, w=w, labels=(s >= 2), sz=14)
    # header with title + legend
    fsz = 14 if s < 2 else 17
    lines = LEGEND[view]
    head_h = 30 + len(lines) * (fsz + 7) + 8
    W = max(im.width, 860 if s >= 2 else 700)
    canvas = Image.new('RGB', (W, head_h + im.height), (255, 255, 255))
    canvas.paste(im, (0, head_h))
    d = ImageDraw.Draw(canvas)
    d.text((8, 6), TITLE[view] + f'  ({s:g}x; crop x {box[0]}-{box[2]}, y {box[1]}-{box[3]})',
           font=D.font(fsz + 1, True), fill=(0, 0, 0))
    y = 30
    for col, txt in lines:
        d.rectangle([8, y + 3, 30, y + fsz - 1], fill=col, outline=(0, 0, 0))
        d.text((38, y), txt, font=D.font(fsz), fill=(0, 0, 0))
        y += fsz + 7
    name = f'{OUT}/overlay_{view}_{s:g}x.png'
    canvas.save(name)
    return name


if __name__ == '__main__':
    for v in ('front_clothed', 'front_bare', 'herleft_clothed', 'herleft_bare'):
        for s in (1, 2):
            print(make(v, s))
