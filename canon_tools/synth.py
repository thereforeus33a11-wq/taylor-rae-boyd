"""synth.py: a made-up test figure of ellipses with known pieces (tests only; no art of anyone).

Every piece is a filled, outlined, rotated ellipse rendered with 4x supersampling, so it has soft edges and a known
true alpha. The composite of the pieces in z order over a flat background is the "base" a cut starts from; the full
ellipses are what a PAINT step would deliver (each painted past its joint, hidden where a higher piece covers it).
Pivots sit on the made-up figure, named with the spec's bone names."""
import numpy as np

W, H = 320, 480
BG = (201, 201, 203)
SS = 4
BAND_FRAC = 0.25      # the tiny made-up figure is about 17% soft edge; a master-size cut is under 1%

# id, bone, z, centre, (rx, ry), angle deg, fill rgb
PARTS = [
    ('thigh_R', 'thigh_R', 10, (135, 300), (24, 62), -4, (214, 170, 150)),
    ('thigh_L', 'thigh_L', 11, (185, 300), (24, 62), 4, (212, 168, 148)),
    ('shin_R', 'shin_R', 12, (132, 395), (17, 52), -2, (206, 160, 140)),
    ('shin_L', 'shin_L', 13, (188, 395), (17, 52), 2, (204, 158, 138)),
    ('foot_R', 'foot_R', 14, (126, 452), (20, 10), 0, (60, 52, 70)),
    ('foot_L', 'foot_L', 15, (194, 452), (20, 10), 0, (60, 52, 70)),
    ('pelvis', 'pelvis', 20, (160, 238), (58, 34), 0, (216, 172, 152)),
    ('belly', 'lumbar', 21, (160, 195), (38, 34), 0, (220, 176, 156)),
    ('chest', 'chest', 22, (160, 145), (44, 38), 0, (222, 178, 158)),
    ('upperArm_R', 'upperArm_R', 18, (104, 150), (13, 40), 16, (210, 166, 146)),
    ('upperArm_L', 'upperArm_L', 19, (216, 150), (13, 40), -16, (210, 166, 146)),
    ('forearm_R', 'forearm_R', 23, (86, 222), (11, 40), 10, (208, 164, 144)),
    ('forearm_L', 'forearm_L', 24, (234, 222), (11, 40), -10, (208, 164, 144)),
    ('hand_R', 'hand_R', 25, (76, 272), (11, 15), 6, (205, 160, 140)),
    ('hand_L', 'hand_L', 26, (244, 272), (11, 15), -6, (205, 160, 140)),
    ('neck', 'neckLow', 27, (160, 100), (14, 16), 0, (218, 174, 154)),
    ('head', 'head', 28, (160, 62), (30, 36), 3, (224, 182, 162)),
]
OUTLINE = (70, 40, 46)

# rough pivots on the made-up figure (frame px), spec bone names
PIVOTS = {
    'pelvis': (160, 240), 'lumbar': (160, 215), 'chest': (160, 175), 'neckLow': (160, 112), 'head': (160, 86),
    'clav_R': (150, 118), 'clav_L': (170, 118), 'upperArm_R': (112, 118), 'upperArm_L': (208, 118),
    'forearm_R': (94, 186), 'forearm_L': (226, 186), 'hand_R': (79, 258), 'hand_L': (241, 258),
    'thigh_R': (138, 248), 'thigh_L': (182, 248), 'shin_R': (133, 350), 'shin_L': (187, 350),
    'foot_R': (130, 444), 'foot_L': (190, 444),
}


INSET = 10.0          # each child piece is painted this far past its joint pivot (toward its parent)
_PARENT_OF = {'lumbar': 'pelvis', 'chest': 'lumbar', 'neckLow': 'chest', 'head': 'neckLow',
              'upperArm_R': 'clav_R', 'upperArm_L': 'clav_L', 'forearm_R': 'upperArm_R', 'forearm_L': 'upperArm_L',
              'hand_R': 'forearm_R', 'hand_L': 'forearm_L', 'thigh_R': 'pelvis', 'thigh_L': 'pelvis',
              'shin_R': 'thigh_R', 'shin_L': 'thigh_L', 'foot_R': 'shin_R', 'foot_L': 'shin_L'}


def _place_pivots():
    """Put each child bone's pivot on its piece's axis, INSET px inside the piece's end toward the parent's pivot,
    so every piece is painted past its joint by a known amount."""
    piv = dict(PIVOTS)
    by_bone = {p[1]: p for p in PARTS}
    for b in ['lumbar', 'chest', 'neckLow', 'head', 'upperArm_R', 'upperArm_L', 'forearm_R', 'forearm_L', 'hand_R',
              'hand_L', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'foot_R', 'foot_L']:
        _, _, _, (cx, cy), (rx, ry), ang, _ = by_bone[b]
        px, py = piv[_PARENT_OF[b]]
        d = np.array([px - cx, py - cy], float)
        d /= np.linalg.norm(d)
        t = np.radians(ang)
        u = d[0] * np.cos(t) + d[1] * np.sin(t)
        v = -d[0] * np.sin(t) + d[1] * np.cos(t)
        ext = 1.0 / np.sqrt((u / rx) ** 2 + (v / ry) ** 2)
        piv[b] = (round(float(cx + d[0] * (ext - INSET)), 2), round(float(cy + d[1] * (ext - INSET)), 2))
    return piv


PIVOTS = _place_pivots()


def _ellipse_cov(cx, cy, rx, ry, ang, inset=0.0):
    """Supersampled coverage (H, W) in 0..1 of an ellipse shrunk by inset px."""
    ys, xs = np.mgrid[0:H * SS, 0:W * SS].astype(np.float64)
    xs = (xs + 0.5) / SS
    ys = (ys + 0.5) / SS
    t = np.radians(ang)
    dx, dy = xs - cx, ys - cy
    u = dx * np.cos(t) + dy * np.sin(t)
    v = -dx * np.sin(t) + dy * np.cos(t)
    inside = (u / max(rx - inset, 0.5)) ** 2 + (v / max(ry - inset, 0.5)) ** 2 <= 1.0
    return inside.reshape(H, SS, W, SS).mean(axis=(1, 3))


def part_rgba(p):
    """Float straight-alpha RGBA (H, W, 4) of one part: fill with a 2 px outline, soft edges."""
    _, _, _, (cx, cy), (rx, ry), ang, fill = p
    outer = _ellipse_cov(cx, cy, rx, ry, ang)
    inner = _ellipse_cov(cx, cy, rx, ry, ang, inset=2.0)
    rgb = np.zeros((H, W, 3))
    # inner fill over outline colour, weighted by the inner coverage share inside the outer
    share = np.where(outer > 0, inner / np.maximum(outer, 1e-9), 0)
    # a little shading across the ellipse so colour fields are not flat
    yy = np.arange(H)[:, None] * np.ones((1, W))
    shade = (yy - cy) / max(ry, 1) * 6.0
    for c in range(3):
        rgb[..., c] = share * np.clip(fill[c] - shade, 0, 255) + (1 - share) * OUTLINE[c]
    return np.dstack([rgb, outer])


def figure():
    """(base uint8 (H,W,3), labels int (H,W) with -1 = background, names in z order, parts {name: float RGBA},
    true alpha {name: (H,W)})."""
    order = sorted(PARTS, key=lambda p: p[2])
    names = [p[0] for p in order]
    parts = {p[0]: part_rgba(p) for p in order}
    comp = np.zeros((H, W, 3)) + np.array(BG, np.float64)
    lab = np.full((H, W), -1, np.int32)
    for i, n in enumerate(names):
        a = parts[n][..., 3:4]
        comp = comp * (1 - a) + parts[n][..., :3] * a
        lab[parts[n][..., 3] >= 0.5] = i
    base = np.clip(np.round(comp), 0, 255).astype(np.uint8)
    return base, lab, names, parts


def to_u8(rgba_f):
    a = np.clip(np.round(rgba_f[..., 3] * 255), 0, 255).astype(np.uint8)
    rgb = np.clip(np.round(rgba_f[..., :3]), 0, 255).astype(np.uint8)
    out = np.dstack([rgb, a])
    out[a == 0] = 0
    return out


def garment(base):
    """A made-up top: a soft-edged band over the chest and belly, composited over base.
    Returns (dressed uint8, true alpha float (H,W), hard mask bool)."""
    cov = _ellipse_cov(160, 170, 52, 30, 0)
    ys = np.arange(H)[:, None] * np.ones((1, W))
    col = np.dstack([40 + 0 * ys, 60 + 0.1 * (ys - 140), 120 + 0 * ys])
    a = cov[..., None]
    dressed = np.clip(np.round(base * (1 - a) + col * a), 0, 255).astype(np.uint8)
    return dressed, cov, cov >= 0.5


def big_figure(W2=3872, H2=5808, seed=0, paint=False):
    """The same made-up figure at master size (for the memory test), drawn part by part inside each part's bbox:
    analytic soft edges (about 1.5 px), no frame-sized float arrays. Returns (base uint8, labels int32, names), plus
    {name: (x0, y0, RGBA uint8 crop)} of each whole part (what PAINT would deliver) when paint=True."""
    crops = {}
    sx, sy = W2 / W, H2 / H
    s = min(sx, sy)
    order = sorted(PARTS, key=lambda p: p[2])
    names = [p[0] for p in order]
    base = np.empty((H2, W2, 3), np.uint8)
    base[:] = BG
    lab = np.full((H2, W2), -1, np.int32)
    for i, (_, _, _, (cx, cy), (rx, ry), ang, fill) in enumerate(order):
        cx, cy, rx, ry = cx * sx, cy * sy, rx * s, ry * s
        r = max(rx, ry) + 3
        x0, x1 = max(int(cx - r), 0), min(int(cx + r) + 1, W2)
        y0, y1 = max(int(cy - r), 0), min(int(cy + r) + 1, H2)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        t = np.radians(ang)
        dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
        u = dx * np.cos(t) + dy * np.sin(t)
        v = -dx * np.sin(t) + dy * np.cos(t)
        rn = np.sqrt((u / rx) ** 2 + (v / ry) ** 2)
        sd = (rn - 1) * min(rx, ry)                       # about the signed distance to the rim, px
        cov = np.clip(0.5 - sd / 1.5, 0, 1)
        ink = np.clip(0.5 - (sd + 2 * s) / 1.5, 0, 1)     # inner fill edge, 2 px x scale inside
        col = np.empty(cov.shape + (3,), np.float32)
        for c in range(3):
            col[..., c] = ink * fill[c] + (1 - ink) * OUTLINE[c]
        a = cov[..., None]
        sub = base[y0:y1, x0:x1].astype(np.float32)
        base[y0:y1, x0:x1] = np.clip(np.round(sub * (1 - a) + col * a), 0, 255).astype(np.uint8)
        lab[y0:y1, x0:x1][cov >= 0.5] = i
        if paint:
            rgba = np.dstack([np.clip(np.round(col), 0, 255), np.clip(np.round(cov * 255), 0, 255)]).astype(np.uint8)
            rgba[rgba[..., 3] == 0] = 0
            crops[order[i][0]] = (x0, y0, rgba)
    if paint:
        return base, lab, names, crops
    return base, lab, names


def big_pivots(W2=3872, H2=5808):
    """PIVOTS scaled to big_figure's frame."""
    sx, sy = W2 / W, H2 / H
    return {k: (x * sx, y * sy) for k, (x, y) in PIVOTS.items()}
