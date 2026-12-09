"""Build HIS 2D face rig (Taylor Rae Boyd, subject "taylor-him") from the aligned face variants.

Adapted from the earlier rig builder (taylor/face/build_rig.py, made for an older character design). What changed for him:
  * irises are plum-violet with a dark pupil that merges into the heavy upper lid, not aqua
  * the sclera is a pinkish white with a grey-mauve lid-shadow band (the fill model keeps that band)
  * hair is white + black + crimson; hair_front comes from the body step's hair mask, so it includes the black
    fringe over his right eye (image-left) and the white lock tips on his left brow
  * all detection runs on the 2x aligned images (1280 px, canon_x = 525 + x/2), plates are written at body scale (1x)
  * the neutral plate keeps the canon's own pixels everywhere except where the iris was removed

python3 build_rig_him.py <rig_him dir> <out rig dir>

Writes into <out>:
  plates/<name>.png, plates/<name>_open.png   expression plates (irises removed) and eye-opening alpha (L mask)
  plates/eye_<state>.png, plates/eye_<state>_open.png, plates/closed_<expr>.png (+ _open), plates/eye_region.png
  mouths/<X>.png, iris_L.png, iris_R.png, hair_front.png, rig.json (weights/body are added by post_rig_him.py)
Iris keys: "L" = image-left = HIS RIGHT eye (under the black fringe); "R" = image-right = HIS LEFT eye.
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image

RH, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + '/plates', exist_ok=True)
os.makedirs(OUT + '/mouths', exist_ok=True)
AL = RH + '/face/aligned/'
OX, OY, S = 525, 40, 2                    # head crop origin in the canon/body, aligned scale
CW = 640                                  # head crop size at 1x
# repair step: body.png with its background flattened to the app's GL clear colour (tools/flatten_bg_him.py). The
# figure is pixel-identical to body.png; hair_front's soft edges now carry the same background as body.jpg.
BODY = np.asarray(Image.open(RH + '/repair/body_flat.png').convert('RGB')).astype(np.float32)
IW, IH = BODY.shape[1], BODY.shape[0]
assert (IW, IH) == (1664, 2496), (IW, IH)
HEAD1 = BODY[OY:OY + CW, OX:OX + CW].copy()          # canon head crop, 1x (body.png == canon here)

# eye search boxes, canon px [x0, y0, x1, y1]; L = image-left (his right eye), R = image-right (his left eye)
EYEBOX = {'L': (726, 336, 814, 404), 'R': (858, 322, 948, 396)}
EXPR = {'neutral': 'neutral', 'smile': 'x_smile', 'grin': 'x_grin', 'laugh': 'x_laugh', 'angry': 'x_angry',
        'annoyed': 'x_annoyed', 'sad': 'x_sad', 'shy': 'x_shy', 'smug': 'x_smug', 'surprised': 'x_surprised',
        'think': 'x_think', 'worried': 'x_worried', 'pout': 'x_pout'}
EYES = {'half': 'e_half', 'wide': 'e_wide', 'closed': 'e_closed'}
MOUTH = {'talk': 'v_talk', 'A': 'v_A', 'E': 'v_E', 'F': 'v_F', 'O': 'v_O', 'U': 'v_U'}
CLOSED = {k: 'c_' + k for k in ['angry', 'annoyed', 'grin', 'pout', 'sad', 'shy', 'smile', 'smug', 'surprised',
                                'think', 'worried']}

# base hair mask (body step), 1x and 2x in head-crop coords
HAIR1 = np.asarray(Image.open(RH + '/body/masks/hair.png'))[OY:OY + CW, OX:OX + CW] > 127
# The body step's hair mask also took in the upper liner of his right eye (#070404 touches the black fringe #141313)
# and a 1 px line down that pupil. hair_front is drawn over every blink and expression, so those must go: inside the
# eye zones drop very dark pixels (liner/pupil Y 2-6; the fringe is Y 17-23), and in his right brow's gap drop the
# warm brow pixels (#1F1110, R-G ~14; the fringe is neutral).
_h = HEAD1
_Y = 0.3 * _h[..., 0] + 0.59 * _h[..., 1] + 0.11 * _h[..., 2]
_z = np.zeros((CW, CW), bool)
for (x0, y0, x1, y1) in [(722, 350, 818, 396), (856, 340, 966, 392)]:
    _z[y0 - OY:y1 - OY, x0 - OX:x1 - OX] = True
_rm = _z & (_Y < 12)
_bz = np.zeros((CW, CW), bool); _bz[326 - OY:344 - OY, 752 - OX:792 - OX] = True
_rm |= _bz & ((_h[..., 0] - _h[..., 1]) > 8) & (_Y < 70)
HAIR_REMOVED = HAIR1 & _rm
HAIR1 = HAIR1 & ~_rm
_n, _lab, _st, _ = cv2.connectedComponentsWithStats(HAIR1.astype(np.uint8), connectivity=8)
_small = np.zeros(_n, bool); _small[1:] = _st[1:, 4] < 12
HAIR_REMOVED |= _small[_lab]
HAIR1 &= ~_small[_lab]
HAIR2 = cv2.resize(HAIR1.astype(np.uint8), (CW * S, CW * S), interpolation=cv2.INTER_NEAREST) > 0
SKIN1 = np.asarray(Image.open(RH + '/body/masks/skin.png'))[OY:OY + CW, OX:OX + CW] > 127


def load2(tag):
    return np.asarray(Image.open(AL + tag + '.png').convert('RGB')).astype(np.float32)


def down(a2):
    return cv2.resize(a2, (CW, CW), interpolation=cv2.INTER_AREA)


def cbox2(b):   # canon box -> 2x crop index box
    return int((b[0] - OX) * S), int((b[1] - OY) * S), int((b[2] - OX) * S), int((b[3] - OY) * S)


def to_canon(x2, y2):   # 2x pixel index -> canon continuous coordinate
    return OX + (x2 + 0.5) / S, OY + (y2 + 0.5) / S


def fill_holes(m):
    ff = np.pad(m.astype(np.uint8), 1).copy()
    cv2.floodFill(ff, None, (0, 0), 2)
    return ff[1:-1, 1:-1] != 2


def colour_masks(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    mx, mn = a.max(2), a.min(2)
    # plum-violet iris incl. the dark rim (#462747) and the bright lower crescent (#6E3D6C); skin/eyeshadow have R >> B
    purple = (B - G >= 10) & (R - G >= 5) & (np.abs(R - B) <= 34) & (Y < 150) & (B >= 28)
    # sclera #E8DBE0 and its grey-mauve lid-shadow band #9E9298..#B4A9AE: light, low chroma, B >= G
    white = (Y > 128) & (mx - mn < 32) & (B >= G - 3)
    dark = mx < 70
    return purple, white, dark, Y


BROW_ZONES = [(736, 316, 806, 356), (846, 288, 952, 356)]     # his right brow (gap in the fringe), his left brow


def brows1(a1):
    """brow pixels (#1F1110: dark and warm) at 1x in head-crop coords, without the liner (#070404, neutral) or hair"""
    R, G, B = a1[..., 0], a1[..., 1], a1[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    m = (Y < 62) & (R - B >= 7) & (R - G >= 6)
    z = np.zeros(m.shape, bool)
    for x0, y0, x1, y1 in BROW_ZONES:
        z[y0 - OY:y1 - OY, x0 - OX:x1 - OX] = True
    liner = (Y < 26) & (np.abs(R - B) < 7) & z
    near_liner = cv2.dilate(liner.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    m &= z & ~HAIR1 & ~near_liner
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        w = max(st[i, 2], 1)
        keep[i] = st[i, 4] >= 25 and st[i, 4] / w >= 2.5          # thin 1-2 px strips are liner/lid edges
    return keep[lab]


def drop_in_eye(b):
    """repair step: brows never sit inside an eye opening. Drop 'brow' pieces that lie mostly inside the hull of the
    eye openings (c_grin's dark outer lid crease at ~922-932, 352-355 passed the brow colour test, which cut a hole in
    closed_grin's overlay alpha so the open eye's liner and sclera showed through every grin blink)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(b.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        comp = lab == i
        keep[i] = (comp & EYE_HULL1).sum() / comp.sum() < 0.5
    return keep[lab]


def balls1(a1):
    """repair step: the 2 black balls of the brow barbell in his left brow (#221717, ~6 px, at x ~916-920). Their
    near-black cores read as liner to brows1, so a blink overlay used to draw its own lower ball next to the open
    plate's one (closed_sad showed 3 balls). Round dark blobs only: brows are 25+ px wide, liner pieces are thin."""
    R, G, B = a1[..., 0], a1[..., 1], a1[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    m = (Y < 60) & (np.abs(R - B) < 30)
    z = np.zeros(m.shape, bool); z[290 - OY:352 - OY, 900 - OX:942 - OX] = True
    m &= z & ~HAIR1
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        keep[i] = 4 <= w <= 8 and 4 <= h <= 8 and area >= 14 and 910 <= x + OX + w / 2 <= 928
    out = keep[lab]
    # + 2 px for the pale outline halo every ball has (a halo left in the overlay shows as a faint pale ring)
    out = cv2.dilate(out.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    return out & ~(cv2.dilate(EYE_HULL1.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)


BALLS_LOG = {}


def overlay_alpha(tags):
    """eye-region alpha for a blink / eye-state overlay, kept off the brows (and the brow barbell's balls) of both
    images it mixes"""
    b = np.zeros((CW, CW), bool)
    bb = np.zeros((CW, CW), bool)
    nb = 0
    for t in tags:
        a1 = down(load2(t))
        bl = balls1(a1)
        nb += cv2.connectedComponents(bl.astype(np.uint8))[0] - 1
        b |= drop_in_eye(brows1(a1))
        bb |= bl
    BALLS_LOG['+'.join(tags)] = nb
    b = cv2.dilate(b.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
    keep_out = np.clip(cv2.GaussianBlur(b, (0, 0), 1.6) * 1.6, 0, 1)
    # the balls get a tight keep-out (ball + halo, light feather): the skin round them matches in both images, while a
    # wide soft edge would reach the open eye's liner just below (closed_sad showed a soft dark trace of it)
    keep_ball = np.clip(cv2.GaussianBlur(bb.astype(np.float32), (0, 0), 0.7) * 1.5, 0, 1)
    keep_out = np.maximum(keep_out, keep_ball)
    return EYEREG_FINAL * (1 - keep_out), (b > 0) | bb


def eye_masks(a2):
    """per eye: (iris-ish pixels, opening) as full 2x bool arrays. opening = sclera + iris + pupil, never hair."""
    purple, white, dark, Y = colour_masks(a2)
    hd = cv2.dilate(HAIR2.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    res = {}
    for k, b in EYEBOX.items():
        x0, y0, x1, y1 = cbox2(b)
        box = np.zeros(a2.shape[:2], bool); box[y0:y1, x0:x1] = True
        pu = purple & box & ~HAIR2
        wh = white & box & ~hd
        pu = cv2.morphologyEx(pu.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        n, lab, st, _ = cv2.connectedComponentsWithStats(pu.astype(np.uint8), connectivity=8)
        pk = np.zeros(n, bool); pk[1:] = st[1:, 4] >= 60
        pu = pk[lab]
        near = cv2.dilate(pu.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
        wh = cv2.morphologyEx(wh.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        n, lab, st, _ = cv2.connectedComponentsWithStats(wh.astype(np.uint8), connectivity=8)
        wk = np.zeros(n, bool)
        for i in range(1, n):
            comp = lab == i
            # sclera pieces must touch the iris (kills skin/forehead gaps between fringe strands)
            if st[i, 4] >= 40 and (near & comp).any():
                wk[i] = True
        m = pu | wk[lab]
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) > 0
        m = fill_holes(m) & box & ~HAIR2
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        irs = m & (purple | dark | (Y < 110))
        res[k] = (irs, m)
    return res


def iris_fit(irs, ope, r_rng=(27, 42)):
    """(cx, cy, r) of the disc whose visible part (disc & opening) best matches the iris pixels, 2x index coords"""
    irs = irs & ope
    if irs.sum() < 60:
        return None
    ys, xs = np.where(irs)
    gx, gy = xs.mean(), ys.mean()
    x0, x1 = int(xs.min()) - 14, int(xs.max()) + 15
    y0, y1 = int(ys.min()) - 46, int(ys.max()) + 14
    x0, y0 = max(x0, 0), max(y0, 0)
    sub = (slice(y0, y1), slice(x0, x1))
    O, I = ope[sub], irs[sub]
    YY, XX = np.mgrid[y0:y1, x0:x1].astype(np.float32)

    def err(cx, cy, r):
        disc = (XX - cx) ** 2 + (YY - cy) ** 2 <= r * r
        return np.logical_xor(disc & O, I).sum()

    best = (1e9, gx, gy, 33)
    for r in range(r_rng[0], r_rng[1] + 1, 2):
        for cy in np.arange(gy - 24, gy + 8.01, 2):
            for cx in np.arange(gx - 10, gx + 10.01, 2):
                e = err(cx, cy, r)
                if e < best[0]:
                    best = (e, cx, cy, r)
    _, bx, by, br = best
    for r in np.arange(br - 2, br + 2.01, 0.5):
        for cy in np.arange(by - 2, by + 2.01, 0.5):
            for cx in np.arange(bx - 2, bx + 2.01, 0.5):
                e = err(cx, cy, r)
                if e < best[0]:
                    best = (e, cx, cy, r)
    e, cx, cy, r = best
    return float(cx), float(cy), float(r), int(e), int(I.sum())


def pupil_of(a2, op, cx, cy, r):
    """visible pupil (dark disc near the iris centre): (x centre, y centre, radius) in 2x index coords, or None"""
    H, W = op.shape
    yy, xx = np.mgrid[0:H, 0:W]
    rad = np.hypot(xx - cx, yy - cy)
    pup = op & (a2.max(2) < 45) & (rad < r * 0.62)
    if pup.sum() < 8:
        return None
    n, lab, st, _ = cv2.connectedComponentsWithStats(pup.astype(np.uint8), connectivity=8)
    i = 1 + int(np.argmax(st[1:, 4]))
    pup = lab == i
    rows = np.where(pup.any(1))[0]
    w, y = max((pup[y].sum(), y) for y in rows)
    xs = np.where(pup[y])[0]
    return float(xs.mean()), float(y), max(3.0, w / 2.0)


def fix_lid(a2, op, cx, cy, r):
    """the pupil's top merges into the upper liner, so the opening has a notch there (it would leave a dark bump on
    the lid line once the iris is painted out). Fit the lid line (opening top) outside the pupil's columns and extend
    the opening up to it through the dark pupil pixels."""
    p = pupil_of(a2, op, cx, cy, r)
    if p is None:
        return op
    pxc, pyc, rp = p
    cols = [x for x in range(int(cx - r + 3), int(cx + r - 2)) if op[:, x].any()]
    xs, tops = [], []
    for x in cols:
        if abs(x - pxc) <= rp + 3:
            continue
        xs.append(x); tops.append(np.where(op[:, x])[0].min())
    if len(xs) < 8:
        return op
    xs, tops = np.float32(xs), np.float32(tops)
    keep = np.ones(len(xs), bool)
    for _ in range(3):
        c = np.polyfit(xs[keep], tops[keep], 2)
        res = np.abs(np.polyval(c, xs) - tops)
        keep = res < max(2.5, np.percentile(res, 75) * 2)
    out = op.copy()
    for x in range(int(pxc - rp - 3), int(pxc + rp + 4)):
        if x < 0 or x >= op.shape[1] or not op[:, x].any():
            continue
        t_fit = int(np.ceil(np.polyval(c, x)))
        t_now = np.where(op[:, x])[0].min()
        t_fit = max(t_fit, int(t_now - 2.2 * rp))
        for y in range(t_fit, t_now):
            if not HAIR2[y, x] and (x - cx) ** 2 + (y - cy) ** 2 <= (r + 2) ** 2:
                out[y, x] = True
    return out


FIXB_LOG = {}


def fix_bottom(op, cx, cy, r, tag='', k=''):
    """repair step (review 1 must-fix 3): the dark bottom rim of the old iris often touches the lower lid, so the
    colour masks leave a shallow notch in the opening's lower edge under the iris. Those rim pixels stayed in the plate
    outside _open: hidden at rest, but a dark dash in the white of the eye when the iris moves up. The lower lid of an
    almond eye is a concave curve (in y-down image rows the bottom is lowest in the middle), so bridge notches with the
    smallest concave curve over the opening's per-column bottoms (upper hull of (x, bottom)), 1 px (2x) short of it
    so the lower lid line is never painted. Only under the iris (disc r+6), never into the hair, at most 8 px (2x) deep.
    sclera_fill then paints the added pixels with the sclera model, and the 1x _open mask grows over them."""
    H, W = op.shape
    xs, bots = [], []
    for x in range(int(cx - r - 12), int(cx + r + 13)):
        if 0 <= x < W and op[:, x].any():
            xs.append(x); bots.append(int(np.where(op[:, x])[0].max()))
    if len(xs) < 8:
        return op
    hull = []
    for p in zip(xs, bots):
        while len(hull) >= 2:
            (ox, oy), (ax, ay) = hull[-2], hull[-1]
            if (ax - ox) * (p[1] - oy) - (ay - oy) * (p[0] - ox) >= 0:   # keep the chain on the max-bottom side
                hull.pop()
            else:
                break
        hull.append(p)
    hx, hy = np.float32([h[0] for h in hull]), np.float32([h[1] for h in hull])
    out = op.copy()
    added = 0
    for x, b in zip(xs, bots):
        nb = int(np.floor(np.interp(x, hx, hy) - 1.0))
        if nb <= b or nb - b > 8:
            continue
        for y in range(b + 1, nb + 1):
            if not HAIR2[y, x] and (x - cx) ** 2 + (y - cy) ** 2 <= (r + 6) ** 2:
                out[y, x] = True; added += 1
    FIXB_LOG[f'{tag}:{k}'] = added
    return out


def sclera_fill(a2, opening, cxy, r, white):
    """paint sclera over the iris inside the opening, shaded by distance below the upper lid (lid-shadow band kept)"""
    H, W = opening.shape
    yy, xx = np.mgrid[0:H, 0:W]
    disc_big = (xx - cxy[0]) ** 2 + (yy - cxy[1]) ** 2 <= (r + 7) ** 2
    top = np.full(W, 10 ** 6)
    cols = np.where(opening.any(0))[0]
    for x in cols:
        top[x] = np.where(opening[:, x])[0].min()
    # smooth the lid line (running median over 9 columns) so single odd columns do not streak the fill
    tc = top[cols].astype(np.float32)
    sm = np.array([np.median(tc[max(0, i - 4):i + 5]) for i in range(len(tc))])
    top[cols] = np.round(sm).astype(int)
    D = 90
    d = np.clip(yy - top[None, :], 0, D)
    samp = white & opening & ~disc_big
    if samp.sum() < 30:
        samp = white & opening
    model = np.zeros((D + 1, 3), np.float32); have = np.zeros(D + 1, bool)
    for k in range(D + 1):
        s = samp & (d >= k - 1) & (d <= k + 1)
        if s.sum() >= 4:
            model[k] = np.median(a2[s], 0); have[k] = True
    if not have.any():
        model[:] = (232, 219, 224); have[:] = True
    idx = np.where(have)[0]
    for c in range(3):
        model[:, c] = np.interp(np.arange(D + 1), idx, model[idx, c])
        model[:, c] = np.convolve(np.pad(model[:, c], 3, mode='edge'), np.ones(7) / 7, 'valid')
    out = a2.copy()
    # fill the disc inside the opening, plus a 2 px collar of the opening's own boundary that still carries violet
    tgt = disc_big & cv2.dilate(opening.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    purple, _, dark, _ = colour_masks(a2)
    tgt &= opening | purple
    out[tgt] = model[d[tgt]]
    return out, tgt


def soft_open(opening2):
    """eye-opening alpha at 1x from the 2x mask, with ~half coverage on boundary pixels"""
    o = cv2.resize(opening2.astype(np.float32), (CW, CW), interpolation=cv2.INTER_AREA)
    o1 = o > 0.5
    al = np.maximum(cv2.GaussianBlur(o, (0, 0), 0.5), o * 0.0)
    al = np.where(o1, np.maximum(al, 0.5), al)
    al[~(cv2.dilate(o1.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)] = 0
    return np.clip(al * 1.1, 0, 1)


# ---------------------------------------------------------------------------------------------------------------
# 1. canonical irises, from the canon neutral (2x = head1280, the canon upscaled) so the rest pose is the canon itself
neutral2 = load2('neutral')
em = eye_masks(neutral2)
IRIS = {}
purple_n, white_n, dark_n, Y_n = colour_masks(neutral2)
fits_log = {}
for k in 'LR':
    irs, op = em[k]
    cx, cy, r, e, npx = iris_fit(irs, op)
    em[k] = (irs, fix_lid(neutral2, op, cx, cy, r))
    IRIS[k] = (cx, cy, r)
    fits_log['canon_' + k] = dict(c2=[cx, cy], r2=r, err=e, px=npx)
R2 = float(np.mean([IRIS[k][2] for k in 'LR']))        # canonical iris radius at 2x
ISZ = int(np.ceil((R2 + 5) * 2 / 2)) * 2                # sprite side at 2x, even
print('canonical iris (2x idx):', IRIS, 'R2', R2, 'sprite', ISZ)


def make_iris_sprite(k):
    """canonical iris sprite from the canon eye. Visible pixels are the canon's own. The part under the heavy lid is
    rebuilt: each column continues the colour of its topmost reliably visible iris pixel, darkening toward the lid
    (the canon's iris is dark at the top), the pupil is completed as a round disc, and the rim is darkened."""
    cx, cy, r0 = IRIS[k]
    r = R2
    irs, op = em[k]
    a = neutral2
    pad = int(r) + 8
    X0, Y0 = int(cx) - pad, int(cy) - pad
    P = a[Y0:Y0 + 2 * pad, X0:X0 + 2 * pad].copy()
    O = op[Y0:Y0 + 2 * pad, X0:X0 + 2 * pad]
    n = 2 * pad
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    lcx, lcy = cx - X0, cy - Y0
    rad = np.hypot(xx - lcx, yy - lcy)
    vis = O & (rad <= r - 0.8)
    pp = pupil_of(a, op, cx, cy, r0)
    if pp is None:
        pxc, pyc, rp = lcx, lcy, r * 0.3
    else:
        pxc, pyc, rp = pp[0] - X0, pp[1] - Y0, pp[2]
    pmask = np.hypot(xx - pxc, yy - pyc) <= rp + 1.5
    core = vis.copy()
    core[2:] &= vis[:-2]                                 # drop the 2 top rows per column (lid-line blend) ...
    core |= vis & pmask                                  # ... except on the pupil (keeps his right eye's catchlight)
    pup_px = core & pmask & (P.max(2) < 60)
    pcol = np.median(P[pup_px], 0) if pup_px.sum() >= 4 else np.float32([10, 4, 10])
    # per-column top colour, from iris (not pupil) pixels
    colc = np.full((n, 3), np.nan, np.float32); tops = np.full(n, -1)
    for x in range(n):
        ys = np.where(core[:, x])[0]
        if not len(ys):
            continue
        tops[x] = ys.min()
        good = [y for y in ys[:6] if not pmask[y, x]]
        if len(good) >= 2 and abs(x - pxc) > rp + 1:
            colc[x] = np.median(P[good, x], 0)
    okx = np.where(~np.isnan(colc[:, 0]))[0]
    for c in range(3):
        colc[:, c] = np.interp(np.arange(n), okx, colc[okx, c])
    colc = np.stack([np.convolve(np.pad(colc[:, c], 2, mode='edge'), np.ones(5) / 5, 'valid') for c in range(3)], 1)
    synth = np.zeros_like(P)
    for x in range(n):
        t = tops[x] if tops[x] >= 0 else int(lcy)
        d = np.clip((t - yy[:, x]) / 18.0, 0, 1)        # 0 at the seam, 1 ~9 canon px above it
        synth[:, x] = colc[x] * (0.92 - 0.3 * d)[:, None]
    # complete the pupil (round, the canon's own colour)
    pa = np.clip(rp + 0.5 - np.hypot(xx - pxc, yy - pyc), 0, 1)[..., None]
    synth = synth * (1 - pa) + pcol * pa
    # darker rim at the disc edge, like the canon's (#462747 .. #2A142C)
    rim = np.float32([44, 21, 46])
    ra = np.clip(rad - (r - 2.4), 0, 1)[..., None]
    synth = synth * (1 - ra) + rim * ra
    # blend: canon pixels where visible (core), synthesized elsewhere, 2 px soft seam
    w = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 0.8)
    w = np.minimum(w, core.astype(np.float32) * 1.0 + 0.0)
    w = cv2.GaussianBlur(w, (0, 0), 0.7)[..., None]
    full = P * w + synth * (1 - w)
    # resample into the sprite square, centred on the fitted centre (continuous coords), 4x supersampled
    S4 = 4
    N = ISZ * S4
    jj, ii = np.mgrid[0:N, 0:N].astype(np.float32)
    off_x = (ii + 0.5) / S4 - ISZ / 2
    off_y = (jj + 0.5) / S4 - ISZ / 2
    col = cv2.remap(full, lcx + off_x, lcy + off_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    rr = np.hypot(off_x, off_y)
    al = np.clip(r + 0.9 - rr, 0, 1)
    spr = np.dstack([np.clip(col, 0, 255), al * 255]).astype(np.float32)
    spr = cv2.resize(spr, (ISZ, ISZ), interpolation=cv2.INTER_AREA)
    Image.fromarray(np.clip(np.round(spr), 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/iris_{k}.png')
    return dict(pupil_r2=float(rp), pupil_c2=[float(pxc + X0), float(pyc + Y0)])


for k in 'LR':
    fits_log['sprite_' + k] = make_iris_sprite(k)

# ---------------------------------------------------------------------------------------------------------------
# 2. face alpha (where a plate replaces the body), eye region (blink/eye-state overlays), mouth alpha
yy1, xx1 = np.mgrid[0:CW, 0:CW]
cy0, cx0 = 430 - OY, 840 - OX
sk = SKIN1 & (yy1 < 503 - OY)
n, lab, st, _ = cv2.connectedComponentsWithStats(sk.astype(np.uint8), connectivity=4)
face = lab == lab[cy0, cx0]
# skin seen between the black fringe strands (his right brow piece shows in a triangular gap at about 757-787,
# 320-345): separate skin pieces inside the face column above the cheeks belong to the face too
for i in range(1, n):
    x, y, w, h, area = st[i]
    ccx, ccy = x + w / 2 + OX, y + h / 2 + OY
    if area >= 25 and 732 <= ccx <= 960 and 296 <= ccy <= 420:
        face |= lab == i
# no ears: they sit outside x 720..982 (canon); keep the face column only
face &= (xx1 >= 718 - OX) & (xx1 <= 984 - OX)
face = cv2.morphologyEx(face.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0
face = fill_holes(face)
# eye openings of every open-eye variant at 1x (for the eye region and to make sure the plate covers them)
open_union = {'L': np.zeros((CW, CW), bool), 'R': np.zeros((CW, CW), bool)}
for tag in list(EXPR.values()) + ['e_half', 'e_wide']:
    a2 = load2(tag)
    for k, (irs, op) in eye_masks(a2).items():
        o1 = cv2.resize(op.astype(np.float32), (CW, CW), interpolation=cv2.INTER_AREA) > 0.3
        open_union[k] |= o1
eyereg = np.zeros((CW, CW), np.float32)
EYE_HULL1 = np.zeros((CW, CW), bool)      # convex hull of every open variant's eye opening (no growth), per eye
for k in 'LR':
    u = open_union[k].astype(np.uint8)
    hull = cv2.convexHull(np.argwhere(u)[:, ::-1].astype(np.int32))
    _hm = np.zeros((CW, CW), np.uint8); cv2.fillConvexPoly(_hm, hull, 1)
    EYE_HULL1 |= _hm > 0
    m = np.zeros((CW, CW), np.uint8); cv2.fillConvexPoly(m, hull, 1)
    # liner above (~7 px) and lashes below (~6 px): grow the hull more upward than downward
    up = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    shifted = np.zeros_like(up); shifted[:-3] = up[3:]                  # bias 3 px upward
    m = np.maximum(up, shifted)
    if k == 'R':   # his left eye: the cat-eye wing up to (961, 342)
        wing = np.array([[930 - OX, 350 - OY], [966 - OX, 336 - OY], [948 - OX, 366 - OY]], np.int32)
        cv2.fillConvexPoly(m, wing, 1)
    eyereg = np.maximum(eyereg, m.astype(np.float32))
EYEREG_CORE = eyereg > 0.5
eyereg = cv2.GaussianBlur(eyereg, (0, 0), 2.2)
eyereg = np.clip((eyereg - 0.05) / 0.6, 0, 1)
EYEREG_FINAL = None   # set once face_a exists
face = face | (cv2.dilate(EYEREG_CORE.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
face_core = cv2.erode(face.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)
face_a = cv2.GaussianBlur(face_core, (0, 0), 2.2)
face_a = np.clip(face_a * 1.08, 0, 1)
face_a = np.maximum(face_a, eyereg)
EYEREG_FINAL = eyereg * np.clip(face_a * 1.5, 0, 1)

# mouth alpha: where the mouth shapes change, inside the face (jaw line stays the body's)
mdiff = np.zeros((CW, CW), np.float32)
for tag in MOUTH.values():
    a = down(load2(tag))
    d = cv2.GaussianBlur(np.abs(a - HEAD1).max(2), (0, 0), 1.2)
    mdiff = np.maximum(mdiff, d)
# the visemes play over every expression, so the sprite must also cover each expression's own mouth (grin, laugh and
# smug corners reach wider than any viseme; left uncovered they stick out past the talking mouth)
xdiff = np.zeros((CW, CW), np.float32)
for tag in EXPR.values():
    if tag == 'neutral':
        continue
    a = down(load2(tag))
    xdiff = np.maximum(xdiff, cv2.GaussianBlur(np.abs(a - HEAD1).max(2), (0, 0), 1.2))
ell = np.zeros((CW, CW), np.uint8)
cv2.ellipse(ell, (841 - OX, 468 - OY), (66, 34), 0, 0, 360, 1, -1)
mch = ((mdiff > 22) | (xdiff > 30)) & ell.astype(bool) & (face_core > 0.5)
mch = cv2.morphologyEx(mch.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
hull = cv2.convexHull(np.argwhere(mch > 0)[:, ::-1].astype(np.int32))
mch = np.zeros((CW, CW), np.uint8); cv2.fillConvexPoly(mch, hull, 1)
mch = cv2.dilate(mch, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)
# stay ~6 px inside the jaw line: the mouth shapes redraw the jaw contour a pixel or two off
mch = np.minimum(mch, cv2.erode(face.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))))
mouth_a = cv2.GaussianBlur(mch, (0, 0), 2.4)
mouth_a = np.clip(mouth_a * 1.1, 0, 1)
mouth_a = np.minimum(mouth_a, face_a)

# boxes (canon px), from the alphas
ys, xs = np.where(face_a > 0.004)
PX0, PY0, PX1, PY1 = xs.min() + OX - 2, ys.min() + OY - 2, xs.max() + OX + 3, ys.max() + OY + 3
# rig.js draws the face canvas on a mesh snapped OUTWARD to a 16 px grid and samples it CLAMP_TO_EDGE, so anything
# opaque on the canvas edge gets smeared over the gap between plate_box and the grid. Snap the box itself to the grid:
# the mesh then covers exactly the plate box (and every layer below also fades to 0 at its border).
G = 16
PX0, PY0 = (PX0 // G) * G, (PY0 // G) * G
PX1, PY1 = -((-PX1) // G) * G, -((-PY1) // G) * G
ys, xs = np.where(mouth_a > 0.004)
MX0, MY0, MX1, MY1 = xs.min() + OX - 1, ys.min() + OY - 1, xs.max() + OX + 2, ys.max() + OY + 2
MX0, MY0, MX1, MY1 = max(MX0, PX0), max(MY0, PY0), min(MX1, PX1), min(MY1, PY1)
print('plate box', (PX0, PY0, PX1, PY1), 'mouth box', (MX0, MY0, MX1, MY1))


def crop1(a, box):   # head-crop array -> canon box crop
    x0, y0, x1, y1 = box
    return a[y0 - OY:y1 - OY, x0 - OX:x1 - OX]


PB = (PX0, PY0, PX1, PY1)
MB = (MX0, MY0, MX1, MY1)

# ---------------------------------------------------------------------------------------------------------------
# 3. plates
manifest = {'subject': 'taylor-him',
            '_note': ('His rig (Taylor Rae Boyd, he/him). All coordinates are body.jpg pixels (1664x2496). Iris key L = '
                      'image-left = HIS RIGHT eye (under the black fringe); R = image-right = HIS LEFT eye. '
                      'Built by rig_him/tools/build_rig_him.py + post_rig_him.py.'),
            'image': 'body.jpg', 'size': [IW, IH], 'head_origin': [OX, OY],
            'plate_box': [int(v) for v in PB], 'mouth_box': [int(v) for v in MB],
            'iris': {'size': ISZ, 'r': round(R2 / S, 2), 'scale': 1 / S,
                     'rest': {k: [round(to_canon(IRIS[k][0], IRIS[k][1])[0], 3), round(to_canon(IRIS[k][0], IRIS[k][1])[1], 3)]
                              for k in 'LR'}},
            'plates': {}, 'eyes': {}, 'mouths': {}, 'closed': {}}
report = {'fits': fits_log, 'plates': {}}


def make_plate(name, tag, with_iris=True):
    a2 = load2(tag)
    out2 = a2.copy()
    centres, info = {}, {}
    op_all = np.zeros((CW, CW), np.float32)
    changed2 = np.zeros(a2.shape[:2], bool)
    if with_iris:
        _, white, _, _ = colour_masks(a2)
        for k, (irs, op) in eye_masks(a2).items():
            if op.sum() < 100:
                continue
            f = iris_fit(irs, op)
            if f is None:
                op_all = np.maximum(op_all, soft_open(op))
                info[k] = 'no iris'
                continue
            cx, cy, r, e, npx = f
            op = fix_lid(a2, op, cx, cy, r)
            op = fix_bottom(op, cx, cy, r, tag, k)
            op_all = np.maximum(op_all, soft_open(op))
            centres[k] = [round(v, 3) for v in to_canon(cx, cy)]
            out2, tgt = sclera_fill(out2, op, (cx, cy), r, white)
            changed2 |= tgt
            info[k] = dict(r=round(r / S, 2), err=e, px=npx)
    if tag == 'neutral':
        # canon pixels everywhere except where the iris was painted out
        o1 = HEAD1.copy()
        ch1 = cv2.resize(changed2.astype(np.float32), (CW, CW), interpolation=cv2.INTER_AREA)
        ch1 = cv2.dilate((ch1 > 0).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
        o1 = o1 * (1 - ch1[..., None]) + down(out2) * ch1[..., None]
    else:
        o1 = down(out2)
    rgba = np.dstack([np.clip(o1, 0, 255), face_a * 255])
    Image.fromarray(np.round(crop1(rgba, PB)).astype(np.uint8), 'RGBA').save(f'{OUT}/plates/{name}.png')
    Image.fromarray(np.round(crop1(op_all, PB) * 255).astype(np.uint8), 'L').save(f'{OUT}/plates/{name}_open.png')
    report['plates'][name] = dict(src=tag, iris=centres, fit=info)
    return centres


for name, tag in EXPR.items():
    manifest['plates'][name] = {'src': tag, 'iris': make_plate(name, tag)}
    print('plate', name, manifest['plates'][name]['iris'], report['plates'][name]['fit'])
for name, tag in EYES.items():
    manifest['eyes'][name] = {'src': tag, 'iris': make_plate('eye_' + name, tag, with_iris=(name != 'closed'))}
    print('eyes', name, manifest['eyes'][name]['iris'], report['plates']['eye_' + name]['fit'])
for name, tag in CLOSED.items():
    manifest['closed'][name] = {'src': tag, 'iris': make_plate('closed_' + name, tag, with_iris=False)}
    print('closed', name)
for name, tag in MOUTH.items():
    a = down(load2(tag))
    rgba = np.dstack([np.clip(a, 0, 255), mouth_a * 255])
    Image.fromarray(np.round(crop1(rgba, MB)).astype(np.uint8), 'RGBA').save(f'{OUT}/mouths/{name}.png')
    manifest['mouths'][name] = {'src': tag}

# eye-region alpha for blink / eye-state overlays (post_rig_him.py writes it into their alpha channel). The shared
# eye_region.png is kept for parity with the old rig; each overlay gets its own copy with both brows (the open
# expression's and its closed version's) cut out, so a blink never touches the brows (c_angry's brow is calmer
# than x_angry's, c_sad's differs from x_sad's).
Image.fromarray(np.round(crop1(EYEREG_FINAL, PB) * 255).astype(np.uint8), 'L').save(f'{OUT}/plates/eye_region.png')
OA = RH + '/work_rig/overlay_alpha'
os.makedirs(OA, exist_ok=True)
pairs = {f'closed_{k}': [EXPR[k], v] for k, v in CLOSED.items()}
pairs.update({f'eye_{k}': ['neutral', v] for k, v in EYES.items()})
brow_dbg = {}
for name, tags in pairs.items():
    al, bm = overlay_alpha(tags)
    Image.fromarray(np.round(crop1(al, PB) * 255).astype(np.uint8), 'L').save(f'{OA}/{name}.png')
    brow_dbg[name] = int(bm.sum())
report['overlay_brow_px'] = brow_dbg
report['fix_bottom_added_px_2x'] = FIXB_LOG
report['barbell_balls_kept_out'] = BALLS_LOG

# hair in front of the face: the canon's hair (white, black fringe, crimson lock, long strand) near the face
hf = cv2.GaussianBlur(HAIR1.astype(np.float32), (0, 0), 0.7)
inside = cv2.dilate((face_a > 0.02).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
hf *= inside
rgba = crop1(np.dstack([HEAD1, hf * 255]), PB).copy()
# fade to 0 at the canvas border (2 px clear + 4 px ramp): the body under it is the same hair, and nothing opaque sits
# on the texture edge for clamping / mipmaps to spread
hh, ww = rgba.shape[:2]
yy, xx = np.mgrid[0:hh, 0:ww]
edge = np.minimum(np.minimum(yy, hh - 1 - yy), np.minimum(xx, ww - 1 - xx)).astype(np.float32)
rgba[..., 3] *= np.clip((edge - 1.5) / 4.0, 0, 1)
Image.fromarray(np.round(rgba).astype(np.uint8), 'RGBA').save(f'{OUT}/hair_front.png')

json.dump(manifest, open(f'{OUT}/rig.json', 'w'), indent=1)
os.makedirs(RH + '/work_rig', exist_ok=True)
json.dump(report, open(RH + '/work_rig/build_report.json', 'w'), indent=1)
# debug masks (head-crop coords) for the previews
Image.fromarray((HAIR1 * 255).astype(np.uint8)).save(RH + '/work_rig/hair_front_mask_headcrop.png')
Image.fromarray((HAIR_REMOVED * 255).astype(np.uint8)).save(RH + '/work_rig/hair_removed_headcrop.png')
np.savez_compressed(RH + '/work_rig/build_masks.npz', face_a=face_a, eyereg=eyereg, mouth_a=mouth_a,
                    open_L=open_union['L'], open_R=open_union['R'])
print('ok')
