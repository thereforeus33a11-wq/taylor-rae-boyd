"""Render the face rig the same way the live app will (Python mirror of the canvas compositing) and make a check sheet.
python preview_rig.py <rigdir> <out.png> [scale]"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw

RD, OUTP = sys.argv[1], sys.argv[2]
SC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
M = json.load(open(RD + '/rig.json'))
body = np.asarray(Image.open(RD + '/body.png').convert('RGB')).astype(np.float32)
px0, py0, px1, py1 = M['plate_box']
mx0, my0, mx1, my1 = M['mouth_box']
ld = lambda p: np.asarray(Image.open(RD + '/' + p)).astype(np.float32)
hair = ld('hair_front.png')
eye_region = ld('plates/eye_region.png') / 255
iris = {k: Image.open(f'{RD}/iris_{k}.png') for k in 'LR'}
ISZ = M['iris']['size'] * M['iris']['scale']


def over(dst, src_rgb, a):
    return dst * (1 - a[..., None]) + src_rgb * a[..., None]


def render(expr, gaze=(0, 0), blink=0.0, mouth=None, crop=(680, 180, 990, 460)):
    img = body.copy()
    P = ld(f'plates/{expr}.png')
    reg = img[py0:py1, px0:px1]
    reg[:] = over(reg, P[..., :3], P[..., 3] / 255)
    # irises, clipped to this plate's eye opening
    op = ld(f'plates/{expr}_open.png') / 255
    cen = M['plates'][expr]['iris']
    lay = np.zeros(reg.shape[:2] + (4,), np.float32)
    for k, (cx, cy) in cen.items():
        x = cx + gaze[0] - ISZ / 2 - px0
        y = cy + gaze[1] - ISZ / 2 - py0
        im = Image.new('RGBA', (px1 - px0, py1 - py0), (0, 0, 0, 0))
        spr = iris[k].resize((int(round(ISZ * 4)), int(round(ISZ * 4))), Image.LANCZOS)
        big = Image.new('RGBA', ((px1 - px0) * 4, (py1 - py0) * 4), (0, 0, 0, 0))
        big.alpha_composite(spr, (int(round(x * 4)), int(round(y * 4))))
        im = np.asarray(big.resize((px1 - px0, py1 - py0), Image.LANCZOS)).astype(np.float32)
        a = im[..., 3] / 255 * op
        reg[:] = over(reg, im[..., :3], a)
    # blink: the closed-eye version of this expression, in the eye region only
    if blink > 0 and expr != 'laugh':
        name = 'closed_' + expr if expr in M['closed'] else 'eye_closed'
        C = ld(f'plates/{name}.png')
        reg[:] = over(reg, C[..., :3], eye_region * blink)
    if mouth:
        S = ld(f'mouths/{mouth}.png')
        r2 = img[my0:my1, mx0:mx1]
        r2[:] = over(r2, S[..., :3], S[..., 3] / 255)
    reg[:] = over(reg, hair[..., :3], hair[..., 3] / 255)
    x0, y0, x1, y1 = crop
    return img[y0:y1, x0:x1]


if __name__ == '__main__':
    exprs = list(M['plates'].keys())
    cols = [('rest', {}), ('look L', {'gaze': (-6, 0)}), ('look R', {'gaze': (6, 0)}), ('look up', {'gaze': (0, -3)}),
            ('look down', {'gaze': (0, 4)}), ('blink', {'blink': 1.0}), ('say A', {'mouth': 'A'}), ('say E', {'mouth': 'E'}),
            ('say O', {'mouth': 'O'})]
    tiles = []
    for e in exprs:
        row = []
        for lab, kw in cols:
            t = render(e, **kw)
            row.append(Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)))
        tiles.append(row)
    tw, th = tiles[0][0].size
    tw2, th2 = int(tw * SC), int(th * SC)
    sheet = Image.new('RGB', (110 + tw2 * len(cols), 24 + th2 * len(exprs)), 'white')
    d = ImageDraw.Draw(sheet)
    for j, (lab, _) in enumerate(cols):
        d.text((110 + j * tw2 + 6, 6), lab, fill='black')
    for i, e in enumerate(exprs):
        d.text((6, 24 + i * th2 + th2 // 2), e, fill='black')
        for j in range(len(cols)):
            sheet.paste(tiles[i][j].resize((tw2, th2), Image.LANCZOS), (110 + j * tw2, 24 + i * th2))
    sheet.save(OUTP)
    print(sheet.size)
