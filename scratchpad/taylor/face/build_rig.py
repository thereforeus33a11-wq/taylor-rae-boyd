"""Build Taylor's 2D face rig from the aligned variants.

python build_rig.py <outdir>

Everything is in front-view pixel coordinates (front_v12 is 1696x2528; the 600px head crop sits at (560,10)).
Output:
  body.png                       the clothed front view (the base everything is drawn on)
  plates/<name>.png              face plate, cut to PLATE_BOX, irises removed (sclera filled in), RGBA with a
                                 feathered face-shaped alpha
  plates/<name>_open.png         eye-opening alpha for that plate (where an iris may show)
  mouths/<name>.png              mouth sprite (feathered), cut to MOUTH_BOX
  iris_L.png / iris_R.png        canonical irises (full discs), centred in their own square
  hair_front.png                 base hair that lies over the face, drawn last so it is always in front
  rig.json                       boxes, iris centres per plate, names
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw

OUT = sys.argv[1]
os.makedirs(OUT + '/plates', exist_ok=True)
os.makedirs(OUT + '/mouths', exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = '/home/user/kyoko-agent/taylor/front_v12.png'
OX, OY = 560, 10                                   # head600 origin in the front view
PX0, PY0, PX1, PY1 = 140, 192, 400, 418            # plate box (head coords)
MX0, MY0, MX1, MY1 = 194, 298, 350, 416            # mouth box (head coords)
EYEBOX = {'L': (146, 228, 256, 302), 'R': (258, 222, 376, 296)}
FACE = [(158, 200), (378, 200), (384, 300), (338, 384), (256, 410), (218, 384), (192, 336), (156, 300)]

EXPR = {'neutral': 'base', 'smile': 'x_smile_1', 'grin': 'x_grin_1', 'laugh': 'x_laugh_1', 'angry': 'x_angry_1',
        'annoyed': 'x_annoyed_0', 'sad': 'x_sad_1', 'shy': 'x_shy_1', 'smug': 'x_smug_0',
        'surprised': 'x_surprised_1', 'think': 'x_think_0', 'worried': 'x_worried_1', 'pout': 'x_pout_0'}
EYES = {'half': 'e_half_1', 'wide': 'e_wide_0', 'closed': 'e_closed_0'}
MOUTH = {'talk': 'v_talk_0', 'A': 'v_A_0', 'E': 'v_E2_1', 'F': 'v_F_1', 'O': 'v_O_1', 'U': 'v_O_0'}
# per-expression closed eyes (from gen2, aligned) are added when present: aligned2/c_<expr>.png
EXTRA = json.load(open(HERE + '/aligned2/picks.json')) if os.path.exists(HERE + '/aligned2/picks.json') else {}

base = np.asarray(Image.open(HERE + '/head600.png').convert('RGB')).astype(np.float32)
H, W = base.shape[:2]


def load(tag):
    if tag == 'base':
        return base.copy()
    p = HERE + ('/aligned2/' if tag.startswith('c_') or tag.startswith('v_E2') else '/aligned/') + tag + '.png'
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def chans(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    return R, G, B, Y


def hair_mask(a):
    R, G, B, Y = chans(a)
    gr, bg = G / np.maximum(R, 1), B / np.maximum(G, 1)
    m = ((gr > 0.865) | ((bg < 0.775) & (gr > 0.74) & (Y > 110))) & (R > 150) & (bg < 0.9)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] > 60
    return keep[lab]


HAIR = hair_mask(base)


def fill_holes(m):
    m = m.astype(np.uint8)
    h, w = m.shape
    ff = np.pad(m, 1).copy()
    cv2.floodFill(ff, None, (0, 0), 2)
    return (ff[1:-1, 1:-1] != 2)


def eye_masks(a):
    """aqua iris, sclera white and the eye opening (where sclera or iris shows), per eye, full-size bool arrays"""
    R, G, B, Y = chans(a)
    aqua = (G > 120) & (B > 100) & (R < 150) & (G - R > 55)
    white = (Y > 165) & (np.max(a, 2) - np.min(a, 2) < 48) & (B >= R - 8)
    hairish = cv2.dilate(hair_mask(a).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    res = {}
    for k, (x0, y0, x1, y1) in EYEBOX.items():
        box = np.zeros(a.shape[:2], bool); box[y0:y1, x0:x1] = True
        aq = aqua & box
        m = (aq | (white & ~hairish)) & box
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0
        m = fill_holes(m) & box
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        keep = np.zeros(n, bool)
        for i in range(1, n):
            comp = lab == i
            if st[i, 4] >= 25 and (aq[comp].any() or st[i, 4] >= 60):
                keep[i] = True
        res[k] = (aq, keep[lab])
    return res


def iris_fit(aq, opening, r, guess):
    """centre of a disc of radius r whose visible part (disc & opening) best matches the iris pixels"""
    iris = fill_holes(cv2.morphologyEx(aq.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0)
    iris = cv2.dilate(iris.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    iris &= opening | aq
    if iris.sum() < 20:
        return None
    ys, xs = np.where(iris)
    gx, gy = xs.mean(), ys.mean()
    yy, xx = np.mgrid[0:H, 0:W]
    best = (1e9, gx, gy)
    x0, x1 = int(xs.min()) - 4, int(xs.max()) + 5
    y0, y1 = int(ys.min()) - 18, int(ys.max()) + 18
    sub = (slice(max(y0, 0), y1), slice(max(x0, 0), x1))
    ope, irs = (opening | iris)[sub], iris[sub]
    YY, XX = yy[sub], xx[sub]
    for cy in np.arange(gy - 10, gy + 10.01, 0.5):
        for cx in np.arange(gx - 6, gx + 6.01, 0.5):
            disc = (XX - cx) ** 2 + (YY - cy) ** 2 <= (r + 1.2) ** 2
            e = np.logical_xor(disc & ope, irs).sum()
            if e < best[0]:
                best = (e, cx, cy)
    return float(best[1]), float(best[2])


def sclera_fill(a, opening, aq, cxy, r):
    """replace the iris inside the opening with sclera, shaded by distance below the upper lid"""
    R, G, B, Y = chans(a)
    white = (Y > 165) & (np.max(a, 2) - np.min(a, 2) < 48) & (B >= R - 8)
    yy, xx = np.mgrid[0:H, 0:W]
    disc_big = (xx - cxy[0]) ** 2 + (yy - cxy[1]) ** 2 <= (r + 3.5) ** 2
    top = np.full(W, 10 ** 6)
    cols = np.where(opening.any(0))[0]
    for x in cols:
        top[x] = np.where(opening[:, x])[0].min()
    d = np.clip(yy - top[None, :], 0, 40)
    samp = white & opening & ~disc_big
    if samp.sum() < 15:
        samp = white & opening
    model = np.zeros((41, 3), np.float32)
    have = np.zeros(41, bool)
    for k in range(41):
        s = samp & (d == k)
        if s.sum() >= 3:
            model[k] = np.median(a[s], 0); have[k] = True
    if not have.any():
        model[:] = (246, 248, 250); have[:] = True
    idx = np.where(have)[0]
    for c in range(3):
        model[:, c] = np.interp(np.arange(41), idx, model[idx, c])
    # smooth the model a little and keep it monotone-ish (lighter further from the lid)
    for c in range(3):
        model[:, c] = np.convolve(np.pad(model[:, c], 2, mode='edge'), np.ones(5) / 5, 'valid')
    out = a.copy()
    tgt = disc_big & opening
    out[tgt] = model[d[tgt]]
    return out


def soft_open(a, opening):
    """eye-opening alpha with a soft edge (about half coverage on the boundary pixels)"""
    o = opening.astype(np.float32)
    al = cv2.GaussianBlur(o, (0, 0), 0.6)
    al = np.maximum(al, o * 0.5)
    al[~(cv2.dilate(opening.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)] = 0
    return np.clip(al * 1.15, 0, 1)


# ---- canonical irises from the wide-open eyes ----
wide = load(EYES['wide'])
em = eye_masks(wide)
IR = {}
IRIS_R = 13.9
ISZ = 36
iris_out = {}
for k in 'LR':
    aq, op = em[k]
    cx, cy = iris_fit(aq, op, IRIS_R, None)
    IR[k] = (cx, cy)
    iris = fill_holes(cv2.morphologyEx(aq.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0)
    # sprite: crop around the centre, alpha = disc of radius r+1.6 (ring included); where the disc was hidden under
    # the lid, mirror the lower half and darken slightly (the top of her iris is the darker part)
    S = ISZ * 4
    big = cv2.resize(wide, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    vis = cv2.resize((op | iris).astype(np.float32), None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR) > 0.5
    ccx, ccy = (cx + 0.5) * 4 - 0.5, (cy + 0.5) * 4 - 0.5
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    sx, sy = xx - S / 2 + ccx, yy - S / 2 + ccy
    rad = np.hypot(xx - S / 2 + 0.5, yy - S / 2 + 0.5) / 4
    col = cv2.remap(big, sx, sy, cv2.INTER_LINEAR)
    vsamp = cv2.remap(vis.astype(np.float32), sx, sy, cv2.INTER_LINEAR) > 0.5
    my = 2 * ccy - sy
    colm = cv2.remap(big, sx, my, cv2.INTER_LINEAR) * np.float32([0.8, 0.86, 0.86])
    col[~vsamp] = colm[~vsamp]
    ring_w = 1.6
    al = np.clip((IRIS_R + ring_w + 0.5 - rad) * 2, 0, 1)
    ring = (rad > IRIS_R - 0.2) & (rad <= IRIS_R + ring_w + 0.5)
    col[ring] = col[ring] * 0.0 + np.float32([14, 62, 62])
    spr = np.dstack([np.clip(col, 0, 255), al * 255]).astype(np.uint8)
    Image.fromarray(spr, 'RGBA').resize((ISZ * 2, ISZ * 2), Image.LANCZOS).save(f'{OUT}/iris_{k}.png')
print('canonical iris centres', IR)

# ---- plates ----
fm = Image.new('L', (W, H), 0); ImageDraw.Draw(fm).polygon(FACE, fill=255)
face_a = cv2.GaussianBlur(cv2.erode(np.asarray(fm), np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 3.5)
mm = Image.new('L', (W, H), 0); ImageDraw.Draw(mm).ellipse((205, 309, 339, 404), fill=255)
mouth_a = cv2.GaussianBlur(np.asarray(mm).astype(np.float32) / 255, (0, 0), 3.5)
manifest = {'image': 'body.png', 'size': [1696, 2528], 'head_origin': [OX, OY],
            'plate_box': [PX0 + OX, PY0 + OY, PX1 + OX, PY1 + OY],
            'mouth_box': [MX0 + OX, MY0 + OY, MX1 + OX, MY1 + OY],
            'iris': {'size': ISZ * 2, 'r': IRIS_R, 'scale': 0.5, 'rest': {k: [IR[k][0] + OX, IR[k][1] + OY] for k in 'LR'}},
            'plates': {}, 'eyes': {}, 'mouths': {}, 'closed': {}}


def make_plate(name, tag, kind):
    a = load(tag)
    em = eye_masks(a)
    out = a.copy()
    op_all = np.zeros((H, W), np.float32)
    centres = {}
    for k in 'LR':
        aq, op = em[k]
        if op.sum() < 25:
            continue
        c = iris_fit(aq, op, IRIS_R, IR[k])
        op_all = np.maximum(op_all, soft_open(a, op))
        if c is None:
            continue
        centres[k] = [c[0] + OX, c[1] + OY]
        out = sclera_fill(out, op, aq, c, IRIS_R)
    alpha = face_a.copy()
    rgba = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)[PY0:PY1, PX0:PX1]
    Image.fromarray(rgba, 'RGBA').save(f'{OUT}/plates/{name}.png')
    oa = (op_all[PY0:PY1, PX0:PX1] * 255).astype(np.uint8)
    Image.fromarray(oa, 'L').save(f'{OUT}/plates/{name}_open.png')
    return centres


for name, tag in EXPR.items():
    manifest['plates'][name] = {'src': tag, 'iris': make_plate(name, tag, 'expr')}
    print('plate', name, manifest['plates'][name]['iris'])
for name, tag in EYES.items():
    manifest['eyes'][name] = {'src': tag, 'iris': make_plate('eye_' + name, tag, 'eye')}
    print('eyes', name, manifest['eyes'][name]['iris'])
for name, tag in EXTRA.items():
    manifest['closed'][name] = {'src': tag, 'iris': make_plate('closed_' + name, tag, 'closed')}
    print('closed', name)
for name, tag in MOUTH.items():
    a = load(tag)
    rgba = np.dstack([np.clip(a, 0, 255), mouth_a * 255]).astype(np.uint8)[MY0:MY1, MX0:MX1]
    Image.fromarray(rgba, 'RGBA').save(f'{OUT}/mouths/{name}.png')
    manifest['mouths'][name] = {'src': tag}

# eye-region alpha for blink overlays (below the brows), stored once
er = np.zeros((H, W), np.float32)
for k, (x0, y0, x1, y1) in EYEBOX.items():
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).ellipse((x0 - 4, y0 + 8, x1 + 4, y1 + 4), fill=255)
    er = np.maximum(er, np.asarray(m).astype(np.float32) / 255)
er = cv2.GaussianBlur(er, (0, 0), 3) * face_a
Image.fromarray((er[PY0:PY1, PX0:PX1] * 255).astype(np.uint8), 'L').save(f'{OUT}/plates/eye_region.png')

# hair in front of the face (from the base), with a soft edge
hf = HAIR.astype(np.float32)
hf = cv2.GaussianBlur(hf, (0, 0), 0.7)
inside = cv2.dilate((face_a > 0.02).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
hf *= inside
rgba = np.dstack([base, hf * 255]).astype(np.uint8)[PY0:PY1, PX0:PX1]
Image.fromarray(rgba, 'RGBA').save(f'{OUT}/hair_front.png')

Image.open(FRONT).convert('RGB').save(f'{OUT}/body.png', optimize=True)
json.dump(manifest, open(f'{OUT}/rig.json', 'w'), indent=1)
print('ok')
