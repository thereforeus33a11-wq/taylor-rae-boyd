"""I1 "bite+": H1's face pushed so it reads at full-body size, then the head layer turned ~3 deg about the neck.

Self-contained (numpy / OpenCV / scipy / PIL). Reads only the closed-fly base and H1's front.png (read-only);
imports nothing from any other study folder. Writes only under fire2/ or /dev/shm/fire2/.
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

sys.dont_write_bytecode = True
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
FIRE2 = SCR + '/fire2'
SHM = '/dev/shm/fire2'
BASE = SCR + '/fly_closed/final/clothed_front.png'
H1 = SCR + '/fire/options/H1/front.png'
H2 = SCR + '/fire/options/H2/front.png'
W, H = 1664, 2496


def check_path(p):
    rp = os.path.realpath(os.path.abspath(p))
    ok = rp.startswith(os.path.realpath(FIRE2) + '/') or rp.startswith(SHM + '/')
    if not ok:
        raise PermissionError('refusing to write outside fire2/ or /dev/shm/fire2: ' + rp)
    return rp


def load(p):
    return np.array(Image.open(p).convert('RGB'))


def save(a, p):
    check_path(p)
    Image.fromarray(a).save(p, optimize=False, compress_level=6)


def lum(a):
    a = a.astype(np.float32)
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def remap_box(img, box, dx, dy, interp=cv2.INTER_CUBIC):
    """Backward map inside box: out(x, y) = img(x + dx, y + dy). dx, dy are arrays over the box."""
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    src = img.astype(np.float32)
    mx = (xx + dx).astype(np.float32)
    my = (yy + dy).astype(np.float32)
    r = cv2.remap(src, mx, my, interp, borderMode=cv2.BORDER_REFLECT)
    out = img.astype(np.float32).copy()
    out[y0:y1, x0:x1] = r
    return out


def to8(a):
    return np.clip(np.rint(a), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ dots (piercing balls) kept round
def find_dot(a, gx, gy, win=7, thr=70):
    L = lum(a)
    X0, Y0 = int(round(gx)) - win, int(round(gy)) - win
    sub = L[Y0:Y0 + 2 * win + 1, X0:X0 + 2 * win + 1] < thr
    lab, n = ndi.label(sub)
    if n == 0:
        return gx, gy
    best = min(range(1, n + 1), key=lambda i: np.hypot(*(np.array(ndi.center_of_mass(lab == i)) - (win, win))))
    cy, cx = ndi.center_of_mass(lab == best)
    return X0 + cx, Y0 + cy


def lift_dots(src, dots, rad):
    """Inpaint the dots out of src (so the warp does not smear them)."""
    hole = np.zeros(src.shape[:2], np.uint8)
    for (x, y) in dots:
        cv2.circle(hole, (int(round(x * 4)), int(round(y * 4))), int(round((rad + 2.5) * 4)), 255, -1,
                   lineType=cv2.LINE_8, shift=2)
    return cv2.inpaint(src, hole, 4, cv2.INPAINT_TELEA)


def stamp_dots(dst, src, pairs, rad):
    """Re-stamp each dot from src (centre (x, y)) at its new centre (nx, ny), round alpha, unscaled."""
    out = dst.astype(np.float32).copy()
    o = src.astype(np.float32)
    for (x, y), (nx, ny) in pairs:
        R = int(rad) + 5
        X0, Y0 = int(x) - R, int(y) - R
        patch = o[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1]
        yy, xx = np.mgrid[0:2 * R + 1, 0:2 * R + 1].astype(np.float32)
        d = np.sqrt((xx + X0 - x) ** 2 + (yy + Y0 - y) ** 2)
        al = np.clip((rad + 0.75 - d) / 1.5, 0, 1).astype(np.float32)
        M = np.float32([[1, 0, nx - x], [0, 1, ny - y]])
        ws = cv2.warpAffine(patch, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        wa = cv2.warpAffine(al, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_LINEAR)[..., None]
        t = out[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1]
        out[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1] = t * (1 - wa) + ws * wa
    return out


# ------------------------------------------------------------------ 1. smirk (on top of H1's)
SMIRK_BOX = (792, 418, 905, 500)
BITES_H1 = [(857.8, 465.9), (822.6, 470.0)]


def smirk_field(p):
    """Content displacement (up = negative) over SMIRK_BOX, evaluated on the output grid.
    His left corner (image right, x ~864) lifts by p['lift_l']; his right corner (image left, x ~818) by
    p['lift_r'] (negative = down). Ramps in along the lip from the mouth centre; fades past each corner."""
    x0, y0, x1, y1 = SMIRK_BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    xm = 841.0
    cl, cr = 864.0, 818.0
    yline = np.interp(xx, [810, 818, 830, 841, 852, 864, 872], [458, 458, 457, 456.5, 456, 455, 455])
    dyy = np.maximum(np.abs(yy - yline) - p['plateau'], 0)
    hy = np.exp(-(dyy / p['sy']) ** 2)
    # his left side
    ul = (xx - xm) / (cl - xm)
    gl = smoothstep(ul) ** p['curve']
    past = np.maximum(xx - cl, 0)
    gl = gl * np.exp(-(past / p['tail']) ** 2)
    # his right side
    ur = (xm - xx) / (xm - cr)
    gr = smoothstep(ur) ** p['curve']
    pastr = np.maximum(cr - xx, 0)
    gr = gr * np.exp(-(pastr / p['tail']) ** 2)
    up = (p['lift_l'] * gl + p['lift_r'] * gr) * hy            # content moves up by `up`
    outx = p['out_l'] * np.exp(-((xx - cl) / 6.0) ** 2 - ((yy - 455.0) / 6.0) ** 2)
    # backward map: output at y takes content from y + up; output at x takes content from x - outx
    return -outx, up


def smirk(img, p, log):
    dots = [find_dot(img, x, y) for x, y in BITES_H1]
    clean = lift_dots(img, dots, 4.5)
    dx, dy = smirk_field(p)
    out = remap_box(clean, SMIRK_BOX, dx, dy)
    # new dot centres: solve x_out + dx(x_out) = x_src by a few fixed-point steps
    x0, y0, _, _ = SMIRK_BOX
    pairs = []
    for (x, y) in dots:
        nx, ny = x, y
        for _ in range(6):
            ix, iy = int(round(nx)) - x0, int(round(ny)) - y0
            nx, ny = x - dx[iy, ix], y - dy[iy, ix]
        pairs.append(((x, y), (float(nx), float(ny))))
    out = stamp_dots(out, img, pairs, 4.5 + 1.6)
    log['smirk_extra'] = dict(params=p, bites=[(round(a, 1), round(b, 1)) for a, b in dots],
                              bites_new=[(round(n[0], 1), round(n[1], 1)) for _, n in pairs])
    return out, pairs


def stroke_alpha(pts, width, taper=(0.4, 0.4), ss=4):
    """Anti-aliased tapered polyline alpha on the full canvas (supersampled)."""
    pts = np.array(pts, np.float64)
    xs0, ys0 = pts.min(0) - 8
    xs1, ys1 = pts.max(0) + 8
    bx0, by0, bx1, by1 = int(xs0), int(ys0), int(xs1) + 1, int(ys1) + 1
    hw, hh = (bx1 - bx0) * ss, (by1 - by0) * ss
    acc = np.zeros((hh, hw), np.float32)
    # dense resample along the polyline
    seg = np.sqrt((np.diff(pts, axis=0) ** 2).sum(1)); tot = seg.sum()
    n = max(int(tot * 4), 8)
    t = np.linspace(0, 1, n)
    cum = np.concatenate([[0], np.cumsum(seg)]) / tot
    px = np.interp(t, cum, pts[:, 0]); py = np.interp(t, cum, pts[:, 1])
    for ti, x, y in zip(t, px, py):
        wt = width * (smoothstep(ti / taper[0]) if ti < taper[0] else 1.0) * \
             (smoothstep((1 - ti) / taper[1]) if ti > 1 - taper[1] else 1.0)
        r = max(wt * ss / 2.0, 0.3 * ss)
        cv2.circle(acc, (int(round((x - bx0) * ss)), int(round((y - by0) * ss))), int(round(r)), 1.0, -1, lineType=cv2.LINE_AA)
    small = cv2.resize(acc, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA)
    A = np.zeros((H, W), np.float32)
    A[by0:by1, bx0:bx1] = np.clip(small, 0, 1)
    return A


def paint(img, A, rgb, strength):
    out = img.astype(np.float32)
    a = (A * strength)[..., None]
    return out * (1 - a) + np.float32(rgb) * a


def multiply(img, A, rgb, strength):
    out = img.astype(np.float32)
    m = out * (np.float32(rgb) / 255.0)
    a = (A * strength)[..., None]
    return out * (1 - a) + m * a


# ------------------------------------------------------------------ 2. cheek raise (smirk side)
CHEEK_BOX = (850, 385, 935, 460)


def cheek_raise(img, p, log):
    x0, y0, x1, y1 = CHEEK_BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    cx, cy = p['cheek_c']
    g = np.exp(-(((xx - cx) / p['cheek_sx']) ** 2 + ((yy - cy) / p['cheek_sy']) ** 2))
    # never touch the jaw outline or the nose/mouth: fade to 0 near the box edges
    ex = smoothstep((xx - x0) / 12.0) * smoothstep((x1 - 1 - xx) / 12.0) * smoothstep((yy - y0) / 10.0) * smoothstep((y1 - 1 - yy) / 10.0)
    up = p['cheek_up'] * g * ex
    out = remap_box(img, CHEEK_BOX, np.zeros_like(up), up)
    log['cheek_raise'] = dict(centre=p['cheek_c'], sigma=(p['cheek_sx'], p['cheek_sy']), px=p['cheek_up'],
                              max_shift=round(float(up.max()), 2))
    return out


# ------------------------------------------------------------------ 3. upper lids a touch heavier
# iris x spans and centres measured on H1 (visible iris: his right x 762-788, y 377-389; his left x 886-912, y 362-375)
EYES = [dict(name='his right', box=(735, 335, 815, 400), span=(757, 794), c=(775.0, 381.0), iris_x=(760, 790)),
        dict(name='his left', box=(855, 320, 965, 385), span=(879, 916), c=(899.5, 366.0), iris_x=(884, 913))]


def liner_bottom(img, e):
    """Per column: the row just above the eye opening (bottom of the first long dark run that sits above eye
    white or iris). Returns xs, smoothed ys (float)."""
    x0, y0, x1, y1 = e['box']
    a = img.astype(np.int32)
    L = lum(img)
    xs, ys = [], []
    for x in range(x0, x1):
        l = L[y0:y1, x]; col = a[y0:y1, x]
        white = (l > 185) & (np.abs(col[:, 0] - col[:, 2]) < 25)
        iris = (col[:, 2] > col[:, 1] + 8) & (col[:, 0] > col[:, 1]) & (l < 170) & (l > 25)
        dark = l < 60
        best = None
        i = 15
        while i < len(l):
            if dark[i]:
                j = i
                while j < len(l) and dark[j]:
                    j += 1
                if j - i >= 4 and j < len(l) and (white[j:j + 4].any() or iris[j:j + 3].any()):
                    best = y0 + j - 0.5
                    break
                i = j
            i += 1
        if best is not None:
            xs.append(x); ys.append(best)
    xs = np.array(xs, float); ys = np.array(ys, float)
    # over the iris the dark top band of the iris joins the liner, so only columns with eye white directly
    # under the liner are used; the lid line is bridged straight across the iris between them
    ok = (xs < e['iris_x'][0]) | (xs > e['iris_x'][1])
    full = np.arange(x0, x1, dtype=float)
    raw = np.interp(full, xs[ok], ys[ok])
    ys_s = ndi.gaussian_filter1d(raw, 1.5, mode='nearest')
    return full, ys_s


def lid_lower(img, e, d, taper=14.0):
    x0, y0, x1, y1 = e['box']
    xs, lb = liner_bottom(img, e)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    ylb = np.interp(xx, xs, lb)
    sx0, sx1 = e['span']
    u = np.where(xx < sx0, sx0 - xx, np.where(xx > sx1, xx - sx1, 0.0))
    w = 0.5 * (1 + np.cos(np.pi * np.clip(u / taper, 0, 1)))
    # ramp on a heavily smoothed lid line, starting below the lid crease (the crease line never moves)
    lbs = ndi.gaussian_filter1d(lb, 6.0, mode='nearest')
    ylbs = np.interp(xx, xs, lbs)
    v = smoothstep((yy - (ylbs - 21)) / 8.0)
    dyv = d * w * v
    src = img.astype(np.float32)
    box = src[y0:y1, x0:x1]
    sh = cv2.remap(np.ascontiguousarray(box), (xx - x0).astype(np.float32), (yy - dyv - y0).astype(np.float32),
                   cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    ynb = ylb + d * w
    beta = np.clip(ynb + 0.5 - yy, 0, 1)
    beta = np.where(dyv > 1e-3, beta, 1.0)
    sh = np.where((dyv > 1e-3)[..., None], sh, box)
    out = src.copy()
    out[y0:y1, x0:x1] = sh * beta[..., None] + box * (1 - beta[..., None])
    return out, dict(xs=xs, lb=lb)


# ------------------------------------------------------------------ face build (canon coordinates)
FACE_BOX = (690, 290, 1000, 505)
PRM = dict(
    lift_l=4.5, lift_r=-1.0, out_l=1.0, sy=7.0, plateau=4.0, tail=8.0, curve=1.3,
    hook=0.75, hook_w=1.7, crease=0.38,
    cheek_c=(890.0, 424.0), cheek_sx=17.0, cheek_sy=12.0, cheek_up=2.5,
    lid=1.5,
)


def build_face(h1img, p=PRM):
    log = {'params': {k: v for k, v in p.items()}}
    a = h1img.astype(np.float32)
    # lids
    for e in EYES:
        a, info = lid_lower(to8(a), e, p['lid'])
    a = to8(a)
    # cheek raise (smirk side)
    a = to8(cheek_raise(a, p, log))
    # smirk
    s, pairs = smirk(a, p, log)
    a = to8(s)
    # the lifted corner, found on the result: rightmost lip pixel near the parting line
    f = a.astype(np.int32)
    lipm = (f[..., 0] - f[..., 1]) > 45
    ys, xs = np.nonzero(lipm[440:470, 850:880])
    cx = xs.max() + 850
    cy = float(np.mean(ys[xs == xs.max()])) + 440
    log['corner_his_left_after_warp'] = (int(cx), round(cy, 1))
    # hook: the parting line turns up past the corner (short, tapered, lip-line colour)
    line_rgb = (118, 46, 50)
    pts = [(cx - 5.0, cy + 0.6), (cx - 1.5, cy + 0.2), (cx + 1.6, cy - 1.0), (cx + 3.6, cy - 3.0), (cx + 4.6, cy - 5.0)]
    A = stroke_alpha(pts, p['hook_w'], taper=(0.35, 0.45))
    a = to8(multiply(a, A, line_rgb, p['hook']))
    # smirk crease: soft warm fold just outside the lifted corner (cheek pushed up)
    cpts = [(cx + 6.5, cy - 7.5), (cx + 8.2, cy - 3.0), (cx + 7.6, cy + 2.5)]
    A2 = cv2.GaussianBlur(stroke_alpha(cpts, 1.4, taper=(0.5, 0.5)), (0, 0), 0.6)
    a = to8(multiply(a, A2, (196, 120, 112), p['crease']))
    log['hook'] = dict(pts=[(round(x, 1), round(y, 1)) for x, y in pts], strength=p['hook'], width=p['hook_w'])
    log['crease'] = dict(pts=[(round(x, 1), round(y, 1)) for x, y in cpts], strength=p['crease'])
    # composite: only the face box can differ from H1
    x0, y0, x1, y1 = FACE_BOX
    out = h1img.copy()
    out[y0:y1, x0:x1] = a[y0:y1, x0:x1]
    return out, log


# ------------------------------------------------------------------ head layer turn about the neck pivot
PIVOT = (846.0, 509.0)


def is_bg(img, tol=16):
    f = img.astype(np.float32)
    ref = np.array([177.6, 174.6, 174.6], np.float32)
    d = np.abs(f - ref).max(-1)
    return d < tol


def head_and_body_masks(img):
    """head: hair + face + ears + earrings (rigid). body: choker and everything from the shoulders down, plus
    the low end of the long strand. Between them (neck skin under the jaw, background) the turn fades out."""
    L = lum(img)
    f = img.astype(np.int32)
    bg = is_bg(img)
    fg = ~bg
    fg = ndi.binary_opening(fg, iterations=1) | (L < 120)
    # jaw outline per column (x 745..950): lowest dark outline pixel of the face above the choker
    jaw = {}
    for x in range(735, 960):
        col = L[430:512, x]
        dk = np.nonzero(col < 120)[0]
        if len(dk):
            jaw[x] = dk.max() + 430
    # choker: very dark, y 500..545, x 790..905
    chok = np.zeros(L.shape, bool)
    sub = (L[495:548, 780:915] < 60)
    chok[495:548, 780:915] = sub
    chok = ndi.binary_closing(chok, iterations=2)
    ys, xs = np.nonzero(chok)
    chok_top = {}
    for x in range(780, 915):
        c = ys[xs == x]
        if len(c):
            chok_top[x] = c.min()
    head = np.zeros(L.shape, bool)
    head[:500] = fg[:500]
    # face/neck split: in the neck columns, head stops at the jaw outline (+1)
    # a smooth cut just above the chin outline (the outline itself and the neck shadow sit in the fade zone,
    # where the turn's displacement is under 2 px), so the cut never makes a stair-step
    neck_x0, neck_x1 = 790, 906
    tops = []
    for x in range(neck_x0, neck_x1):
        col = L[455:515, x]
        dk = np.nonzero(col < 120)[0]
        tops.append(dk.min() + 455 if len(dk) else 505)
    tops = ndi.gaussian_filter1d(ndi.median_filter(np.array(tops, float), 5, mode='nearest'), 3.0, mode='nearest')
    info_cut = {}
    for i, x in enumerate(range(neck_x0, neck_x1)):
        cut = int(np.floor(tops[i] - 2))
        head[cut:, x] = False
        info_cut[x] = cut
    # hair below y 500 (tufts behind the neck, strand top): light/black/crimson hair colours, above the shoulders
    sat = f.max(-1) - f.min(-1)
    hairish = ((L > 185) & (sat < 30)) | (L < 50) | ((f[..., 0] > 120) & (f[..., 1] < 70))
    hz = np.zeros(L.shape, bool); hz[500:528, 700:1000] = True; hz[:, 790:906] = False
    head |= hz & hairish & fg & ~chok
    # body: below the choker top / shoulder line
    body = np.zeros(L.shape, bool)
    body[548:] = True
    body[538:, 700:1000] = True        # neck skin under the choker, throat, strand end: never moved
    body |= chok
    # neck skin under the choker band and the shoulders that rise above y 548 at the sides
    for x in range(600, 1100):
        col = fg[500:560, x]
        if x < 790 or x > 905:
            # shoulder top: first fg row whose colour is skin or tee (not hair) below y 520
            for y in range(520, 560):
                if fg[y, x] and not hairish[y, x]:
                    body[y:, x] = True
                    break
    head &= ~body
    head[:, :540] = False; head[:, 1130:] = False          # the canvas edge band is background, not head
    lab, n = ndi.label(head)
    if n > 1:
        sz = ndi.sum(np.ones(L.shape), lab, range(1, n + 1))
        big = lab == (int(np.argmax(sz)) + 1)
        near = ndi.binary_dilation(big, iterations=12)
        keep = np.unique(lab[near & head])
        head = np.isin(lab, keep[keep > 0])
    head = ndi.binary_fill_holes(head)
    head &= ~body
    return head, body, dict(jaw=jaw, chok_top=chok_top, chin_cut=info_cut)


def rot_inv(xx, yy, deg, c):
    """Inverse of a visual-CCW turn by deg about c (screen coords, y down): source of output (x, y)."""
    t = np.deg2rad(deg)
    cx, cy = c
    dx, dy = xx - cx, yy - cy
    # forward (visual CCW): x' = c + cos*dx + sin*dy ; y' = c - sin*dx + cos*dy  -> inverse is the transpose
    sx = cx + np.cos(t) * dx - np.sin(t) * dy
    sy = cy + np.sin(t) * dx + np.cos(t) * dy
    return sx, sy


def rot_fwd(x, y, deg, c):
    t = np.deg2rad(deg)
    cx, cy = c
    dx, dy = x - cx, y - cy
    return cx + np.cos(t) * dx + np.sin(t) * dy, cy - np.sin(t) * dx + np.cos(t) * dy


def turn_head(img, deg, pivot=PIVOT, far=70.0, log=None):
    head, body, info = head_and_body_masks(img)
    # head mask in output coords (forward-turned)
    M = cv2.getRotationMatrix2D(pivot, deg, 1.0)   # OpenCV: positive = visual counter-clockwise
    head_out = cv2.warpAffine(head.astype(np.uint8) * 255, M, (W, H), flags=cv2.INTER_LINEAR) > 127
    head_out &= ~body
    dH = ndi.distance_transform_edt(~head_out)
    zero = body | (dH > far)
    dZ = ndi.distance_transform_edt(~zero)
    w = dZ / np.maximum(dZ + dH, 1e-6)
    w[head_out] = 1.0
    w[zero] = 0.0
    w = smoothstep(w)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx, sy = rot_inv(xx, yy, deg, pivot)
    mx = (xx + w * (sx - xx)).astype(np.float32)
    my = (yy + w * (sy - yy)).astype(np.float32)
    r = cv2.remap(img.astype(np.float32), mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    out = to8(r)
    still = w <= 0
    out[still] = img[still]
    if log is not None:
        log['turn'] = dict(deg=deg, pivot=pivot, direction='visual counter-clockwise (crown toward image left, '
                           'his left side of the face up)', scale=1.0, resample='one Lanczos pass',
                           head_px=int(head.sum()), fade_px=int(((w > 0) & (w < 1)).sum()), far=far)
    return out, dict(head=head, head_out=head_out, body=body, w=w, mx=mx, my=my, info=info)
