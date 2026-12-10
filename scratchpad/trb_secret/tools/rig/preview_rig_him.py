"""Render HIS rig the way live/js/rig.js composes the face (Python mirror, adapted from taylor/face/preview_rig.py)
and write check sheets.

python3 preview_rig_him.py <rig dir> <preview dir> <rig_him dir>

Mirror of Rig._drawExpression + composeFace (rig.js):
  plate -> (neutral + lids half/wide/closed: eye_<lids>.png overlay) -> irises at centre + gaze, size iris.size*scale,
  clipped (destination-in) by the plate's _open.png -> blink: closed_<expr>.png (or eye_closed.png) at alpha blink,
  skipped for laugh -> mouth sprite at mouth_box, alpha mouthAmt*(1 - 0.4*smileHold) -> hair_front.png -> over body.jpg
All canvas maths in premultiplied RGBA, like the browser.
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

RD, PV, RH = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(PV, exist_ok=True)
M = json.load(open(RD + '/rig.json'))
BODY = np.asarray(Image.open(RD + '/' + M['body']).convert('RGB')).astype(np.float32) / 255
px0, py0, px1, py1 = M['plate_box']
mx0, my0, mx1, my1 = M['mouth_box']
PW, PH = px1 - px0, py1 - py0
SZ = M['iris']['size'] * M['iris']['scale']
_cache = {}


def img(name):
    if name not in _cache:
        a = np.asarray(Image.open(RD + '/' + name).convert('RGBA')).astype(np.float32) / 255
        a[..., :3] *= a[..., 3:4]                      # premultiply
        _cache[name] = a
    return _cache[name]


def over(dst, src, alpha=1.0, ox=0, oy=0):
    """source-over of premultiplied src onto dst at integer offset, with globalAlpha"""
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(ox, 0), max(oy, 0), min(ox + w, W), min(oy + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - oy:y1 - oy, x0 - ox:x1 - ox] * alpha
    d = dst[y0:y1, x0:x1]
    d[:] = s + d * (1 - s[..., 3:4])


def iris_sprite(k):
    key = ('iris', k)
    if key not in _cache:
        a = img(f'iris_{k}.png')
        n = int(round(SZ))
        _cache[key] = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA)
    return _cache[key]


def draw_iris(canvas, k, x, y):
    """drawImage(iris, x, y, SZ, SZ) with a fractional position (bilinear)"""
    s = iris_sprite(k)
    Mx = np.float32([[1, 0, x], [0, 1, y]])
    warped = cv2.warpAffine(s, Mx, (canvas.shape[1], canvas.shape[0]), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    over(canvas, warped)


def draw_expression(expr, lids='open', blink=0.0, gaze=(0.0, 0.0), debug=None):
    ctx = np.zeros((PH, PW, 4), np.float32)
    over(ctx, img(f'plates/{expr}.png'))
    if expr == 'neutral' and lids != 'open' and lids in M['eyes']:
        src = dict(over=f'plates/eye_{lids}.png', open=f'plates/eye_{lids}_open.png', iris=M['eyes'][lids]['iris'])
    else:
        src = dict(over=None, open=f'plates/{expr}_open.png', iris=M['plates'][expr]['iris'])
    if src['over']:
        over(ctx, img(src['over']))
    ic = np.zeros_like(ctx)
    for k in ['L', 'R']:
        c = src['iris'].get(k)
        if not c:
            continue
        draw_iris(ic, k, c[0] + gaze[0] - SZ / 2 - px0, c[1] + gaze[1] - SZ / 2 - py0)
    op = img(src['open'])[..., 3:4]
    ic *= op                                                   # destination-in
    if debug is not None:
        debug['iris_alpha'] = ic[..., 3].copy()
        debug['open'] = op[..., 0].copy()
    over(ctx, ic)
    if blink > 0.001 and expr != 'laugh':
        name = f'plates/closed_{expr}.png' if expr in M['closed'] else 'plates/eye_closed.png'
        over(ctx, img(name), min(1.0, blink))
    return ctx


def compose(expr='neutral', lids='open', blink=0.0, gaze=(0.0, 0.6), mouth=None, mouth_amt=1.0, smile_hold=0.0,
            prev=None, expr_t=1.0, debug=None):
    face = np.zeros((PH, PW, 4), np.float32)
    if prev and prev != expr and expr_t < 1:
        a = draw_expression(prev, lids, blink, gaze)
        b = draw_expression(expr, lids, blink, gaze, debug)
        over(face, a)
        over(face, b, expr_t)
    else:
        face = draw_expression(expr, lids, blink, gaze, debug)
    if mouth and mouth_amt > 0.01:
        amt = mouth_amt * (1 - 0.4 * min(1, max(0, smile_hold)))
        over(face, img(f'mouths/{mouth}.png'), amt, mx0 - px0, my0 - py0)
    hf = img('hair_front.png')
    if debug is not None:
        debug['hair_a'] = hf[..., 3].copy()
    over(face, hf)
    out = BODY.copy()
    reg = out[py0:py1, px0:px1]
    reg[:] = face[..., :3] + reg * (1 - face[..., 3:4])
    return out


def to8(a):
    return np.clip(np.round(a * 255), 0, 255).astype(np.uint8)


FONT = ImageFont.load_default()


def sheet(rows, cols, tiles, path, scale=1.0, title=None):
    th, tw = tiles[0][0].shape[:2]
    tw2, th2 = int(tw * scale), int(th * scale)
    top = 36 if title else 20
    S = Image.new('RGB', (120 + tw2 * len(cols), top + th2 * len(rows)), (24, 24, 28))
    d = ImageDraw.Draw(S)
    if title:
        d.text((6, 4), title, fill=(255, 255, 255), font=FONT)
    for j, c in enumerate(cols):
        d.text((120 + j * tw2 + 4, top - 16), c, fill=(255, 220, 120), font=FONT)
    for i, r in enumerate(rows):
        d.text((6, top + i * th2 + th2 // 2 - 6), r, fill=(160, 220, 255), font=FONT)
        for j in range(len(cols)):
            t = Image.fromarray(to8(tiles[i][j]))
            if scale != 1.0:
                t = t.resize((tw2, th2), Image.LANCZOS)
            S.paste(t, (120 + j * tw2, top + i * th2))
    S.save(path)
    return S.size


FACE_CROP = (700, 250, 1000, 530)      # x0, y0, x1, y1 on the body
EYE_CROP = (722, 318, 978, 408)


def crop(a, c):
    return a[c[1]:c[3], c[0]:c[2]]


REST = (0.0, 0.6)                      # body.js's resting gaze target (gx 0, gy 0.6)
GAZES = [('rest', REST), ('left', (-5.5, 0.3)), ('right', (5.5, 0.3)), ('up', (0.0, -2.8)), ('down', (0.0, 3.6)),
         ('aside up', (4.6, -2.4)), ('aside down', (-4.6, 2.2))]

if __name__ == '__main__':
    exprs = list(M['plates'].keys())
    # 1. every plate: rest, blink, gazes, two mouths
    cols = ['rest', 'blink', 'look left', 'look right', 'look up', 'look down', 'say A', 'say O']
    tiles = []
    for e in exprs:
        row = [compose(e), compose(e, blink=1.0), compose(e, gaze=(-5.5, 0.3)), compose(e, gaze=(5.5, 0.3)),
               compose(e, gaze=(0, -2.8)), compose(e, gaze=(0, 3.6)), compose(e, mouth='A'), compose(e, mouth='O')]
        tiles.append([crop(t, FACE_CROP) for t in row])
    print('plates', sheet(exprs, cols, tiles, PV + '/contact_plates.png', 0.8,
                          'Every expression plate composited on body.jpg (python mirror of rig.js)'))
    # 2. every closed variant: open, half blink, full blink (closed_<expr>.png in the eye region)
    names = list(M['closed'].keys())
    tiles = [[crop(compose(e), FACE_CROP), crop(compose(e, blink=0.5), FACE_CROP), crop(compose(e, blink=1.0), FACE_CROP)]
             for e in names]
    tiles.append([crop(compose('neutral'), FACE_CROP), crop(compose('neutral', blink=0.5), FACE_CROP),
                  crop(compose('neutral', blink=1.0), FACE_CROP)])
    print('closed', sheet(names + ['neutral (eye_closed)'], ['open', 'blink 0.5', 'blink 1.0'], tiles,
                          PV + '/contact_closed.png', 1.0, 'Every closed-eye variant (blink overlay)'))
    # 3. eye states on neutral
    st = ['open'] + list(M['eyes'].keys())
    tiles = [[crop(compose('neutral', lids=s, gaze=g), FACE_CROP) for _, g in GAZES[:5]] for s in st]
    print('eyes', sheet(['lids ' + s for s in st], [n for n, _ in GAZES[:5]], tiles, PV + '/contact_eyes.png', 1.0,
                        'Eye states on the neutral plate (eye_<state>.png overlay + its own opening)'))
    # 4. mouths on neutral, smile (with the wall's smileHold) and angry
    ms = list(M['mouths'].keys())
    rows = ['neutral', 'smile (hold 1)', 'angry']
    tiles = []
    for e, hold in [('neutral', 0), ('smile', 1), ('angry', 0)]:
        tiles.append([crop(compose(e, smile_hold=hold), FACE_CROP)] +
                     [crop(compose(e, mouth=m, smile_hold=hold), FACE_CROP) for m in ms])
    print('mouths', sheet(rows, ['no viseme'] + ms, tiles, PV + '/contact_mouths.png', 1.0,
                          'Mouth shapes (visemes) over three expressions'))
    # 5. gaze check: every open-eye source x 7 gazes, eye crop; red = iris over a non-sclera pixel of the plate
    srcs = [('plate', e) for e in exprs] + [('eyes', s) for s in M['eyes'] if s != 'closed']
    # real hair = the body step's hair mask minus the eye liner/pupil pixels it had swallowed (see build_rig_him.py)
    hm = np.zeros((BODY.shape[0], BODY.shape[1]), bool)
    hm[40:680, 525:1165] = np.asarray(Image.open(RH + '/work_rig/hair_front_mask_headcrop.png')) > 127
    skin_hair = hm[py0:py1, px0:px1]
    report = {}
    tiles, rows = [], []
    for kind, n in srcs:
        e, lids = (n, 'open') if kind == 'plate' else ('neutral', n)
        plate = img(f'plates/{n}.png' if kind == 'plate' else f'plates/eye_{n}.png')
        base_rgb = plate[..., :3] / np.maximum(plate[..., 3:4], 1e-6)
        if kind == 'eyes':
            neu = img('plates/neutral.png')
            a = plate[..., 3:4]
            base_rgb = base_rgb * a + neu[..., :3] / np.maximum(neu[..., 3:4], 1e-6) * (1 - a)
        R_, G, B = base_rgb[..., 0] * 255, base_rgb[..., 1] * 255, base_rgb[..., 2] * 255
        Y = 0.3 * R_ + 0.59 * G + 0.11 * B
        scl = (Y > 120) & (base_rgb.max(2) * 255 - base_rgb.min(2) * 255 < 40) & (B >= G - 6)
        row = []
        worst = 0
        for gname, g in GAZES:
            dbg = {}
            out = compose(e, lids=lids, gaze=g, debug=dbg)
            vis = dbg['iris_alpha'] * (1 - dbg['hair_a'])
            bad = (vis > 0.25) & ~cv2.dilate(scl.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            on_hair = (vis > 0.25) & skin_hair
            worst = max(worst, int(bad.sum()))
            report.setdefault(f'{kind}:{n}', {})[gname] = dict(iris_px=int((vis > 0.25).sum()),
                                                               over_non_sclera=int(bad.sum()),
                                                               over_hair=int(on_hair.sum()))
            t = out.copy()
            reg = t[py0:py1, px0:px1]
            reg[bad] = reg[bad] * 0.3 + np.float32([1, 0, 0]) * 0.7
            row.append(crop(t, EYE_CROP))
        rows.append(f'{kind} {n}')
        tiles.append(row)
    print('gaze', sheet(rows, [n for n, _ in GAZES], tiles, PV + '/contact_gaze.png', 1.0,
                        'Gaze check: 7 iris positions per eye source. Red would mark an iris pixel over anything but sclera'))
    json.dump(report, open(PV + '/gaze_check.json', 'w'), indent=1)
    tot_bad = sum(v['over_non_sclera'] for d in report.values() for v in d.values())
    tot_hair = sum(v['over_hair'] for d in report.values() for v in d.values())
    print('gaze check: iris px over non-sclera', tot_bad, 'over hair', tot_hair)
    # 6. rest neutral vs body.jpg (the plate seams must vanish), and a full-body look with a few expressions
    rest0 = compose('neutral', gaze=(0, 0))
    d = np.abs(rest0 - BODY).max(2)
    print('neutral at gaze (0,0) vs body.jpg: max', float(d.max() * 255), 'mean', float(d.mean() * 255),
          'px > 8/255:', int((d > 8 / 255).sum()))
    dimg = np.dstack([np.clip(d * 255 * 8, 0, 255)] * 3).astype(np.uint8)
    Image.fromarray(np.hstack([to8(crop(rest0, FACE_CROP)), crop(dimg, FACE_CROP)])).save(PV + '/neutral_vs_body.png')
    full = [compose(e, mouth=m) for e, m in [('neutral', None), ('smile', None), ('angry', None), ('laugh', None),
                                             ('surprised', 'O'), ('shy', None)]]
    small = [cv2.resize(f[0:1300, 200:1480], (384, 390), interpolation=cv2.INTER_AREA) for f in full]
    Image.fromarray(to8(np.hstack(small))).save(PV + '/contact_body.png')
    print('ok')
