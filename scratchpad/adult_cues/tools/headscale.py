"""Scale the head layer (hair, face, ears, piercings, upper part of the long strand) as one piece
about a chin/neck anchor, keep the neck, choker, body and lower strand as canon, rebuild the background
behind the old head, re-join the strand, and keep the neck sides meeting the (smaller) jaw.

All masks are computed on the canon; pixel values come from the input image (option A), so A's face
and neck edits are carried along. The head is resampled exactly once (premultiplied Lanczos, PIL box resize)."""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
import canon as C


# ------------------------------------------------------------------ resampling
def scale_layer(rgb, alpha, s, anchor, out_box):
    """Resample (rgb, alpha) scaled by s about anchor (continuous px coords) into out_box (x0,y0,x1,y1).
    Premultiplied, PIL Lanczos with a fractional source box (antialiased). Returns (rgb_f, alpha_f) for out_box."""
    ax, ay = anchor
    X0, Y0, X1, Y1 = out_box
    bx0, by0, bx1, by1 = ax + (X0 - ax) / s, ay + (Y0 - ay) / s, ax + (X1 - ax) / s, ay + (Y1 - ay) / s
    h, w = alpha.shape
    pad = int(np.ceil(max(0, -bx0, -by0, bx1 - w, by1 - h))) + 4
    rgb = np.pad(rgb.astype(np.float32), ((pad, pad), (pad, pad), (0, 0)))
    alpha = np.pad(alpha.astype(np.float32), ((pad, pad), (pad, pad)))
    src_box = (bx0 + pad, by0 + pad, bx1 + pad, by1 + pad)
    size = (X1 - X0, Y1 - Y0)
    pm = rgb.astype(np.float32) * alpha[..., None]
    chans = []
    for c in range(3):
        im = Image.fromarray(pm[..., c], 'F').resize(size, Image.LANCZOS, box=src_box)
        chans.append(np.asarray(im, np.float32))
    al = np.asarray(Image.fromarray(alpha.astype(np.float32), 'F').resize(size, Image.LANCZOS, box=src_box), np.float32)
    al = np.clip(al, 0, 1)
    pmo = np.stack(chans, -1)
    rgbo = np.where(al[..., None] > 1e-3, pmo / np.maximum(al[..., None], 1e-3), 0)
    return np.clip(rgbo, 0, 255), al


def map_pt(p, s, anchor):
    return (anchor[0] + s * (p[0] - anchor[0]), anchor[1] + s * (p[1] - anchor[1]))


# ------------------------------------------------------------------ strand
def strand_extents(can, rows, x_lo, x_hi, start_c, margin=3, deg=2):
    """Per row: (l, r, c) of the long strand. Finds the white/red core per row, fits smooth left/right
    edges (polynomial in y, outliers rejected), then widens by `margin` px to take the outline and its AA."""
    f = can.astype(np.int32); L = C.lum(can)
    raw = {}
    c = start_c
    for y in range(rows[0], rows[1]):
        lo, hi = max(x_lo, int(c) - 12), min(x_hi, int(c) + 12)
        core = [x for x in range(lo, hi) if (L[y, x] > 200 and abs(f[y, x, 0] - f[y, x, 2]) < 30)
                or (f[y, x, 0] - f[y, x, 1] > 60 and f[y, x, 0] > 90)]
        if not core:
            continue
        runs = []; s0 = core[0]; p = core[0]
        for x in core[1:]:
            if x > p + 2:
                runs.append((s0, p)); s0 = x
            p = x
        runs.append((s0, p))
        l, r = min(runs, key=lambda t: abs((t[0] + t[1]) / 2 - c))
        raw[y] = (l, r)
        c = (l + r) / 2.0
    ys = np.array(sorted(raw), np.float64)
    fits = []
    for k in (0, 1):
        v = np.array([raw[y][k] for y in ys], np.float64)
        keep = np.ones(len(ys), bool)
        for _ in range(4):
            p = np.polyfit(ys[keep], v[keep], deg)
            res = v - np.polyval(p, ys)
            # the core edge is ragged where the white turns red; trust the outer envelope
            keep = (res > -2.5) if k == 0 else (res < 2.5)
            keep &= np.abs(res) < 4
        # envelope: shift the fit to the outer 90th percentile of the kept residuals
        sh = np.percentile(res[keep], 10 if k == 0 else 90)
        fits.append((p, sh))
    ext = {}
    for y in range(rows[0], rows[1]):
        l = np.polyval(fits[0][0], y) + fits[0][1] - margin
        r = np.polyval(fits[1][0], y) + fits[1][1] + margin
        ext[y] = (int(np.floor(l)), int(np.ceil(r)), (l + r) / 2.0)
    return ext


def strand_mask(ext, shape=(C.H, C.W)):
    m = np.zeros(shape, bool)
    for y, e in ext.items():
        if e:
            m[y, e[0]:e[1] + 1] = True
    return m


def strand_join(src, ext, y_split, y_end, s, anchor, shape=(C.H, C.W), ramp_in=3.0):
    """Remap the canon strand rows [y_split, y_end) so its top meets the scaled strand end and its bottom
    meets the unchanged canon strand. Returns (rgb_full, alpha_full) for the join rows."""
    ys_new = anchor[1] + s * (y_split - anchor[1])           # where the scaled strand now ends
    c_split = ext[y_split][2]
    c_scaled = anchor[0] + s * (c_split - anchor[0])
    d0 = c_scaled - c_split
    ys = np.array(sorted(ext)); cs = np.array([ext[y][2] for y in ys])
    Y0 = int(np.floor(ys_new)) - 2; Y1 = y_end
    xs_all = [e[0] for e in ext.values() if e] + [e[1] for e in ext.values() if e]
    X0 = int(min(xs_all)) - 16; X1 = int(max(xs_all)) + 16
    gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    t = np.clip((gy - ys_new) / float(y_end - ys_new), 0, 1)
    sm = t * t * (3 - 2 * t)
    y_src = y_split + (gy - ys_new) * (y_end - y_split) / float(y_end - ys_new)
    y_src = np.clip(y_src, y_split - 2, y_end)
    c_src = np.interp(y_src, ys, cs)
    dx = d0 * (1 - sm)
    w = s + (1 - s) * sm
    x_src = (c_src + (gx - (c_src + dx)) / w).astype(np.float32)
    m = strand_mask(ext).astype(np.float32)
    mm = cv2.remap(m, x_src, y_src.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    rgb = cv2.remap(src.astype(np.float32), x_src, y_src.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    onset = np.clip((gy - (ys_new - 1.5)) / ramp_in, 0, 1)
    al = np.clip(mm, 0, 1) * onset
    RGB = np.zeros(shape + (3,), np.float32); A = np.zeros(shape, np.float32)
    RGB[Y0:Y1, X0:X1] = rgb; A[Y0:Y1, X0:X1] = al
    return RGB, A, dict(scaled_end_y=round(ys_new, 1), shift_at_top=round(d0, 1), rows=(Y0, Y1))


# ------------------------------------------------------------------ front neck column
def neck_column_front(can, x_range=(796, 904), y_top=460, y_bot=545):
    """jaw_bottom(x) for the neck columns, and per-row neck extent (outer edges of the neck outlines)."""
    L = C.lum(can)
    jb = {}
    for x in range(x_range[0], x_range[1] + 1):
        start = 476 if 812 < x < 872 else y_top
        col = L[start:y_bot, x]
        ys = np.where(col < 90)[0]
        if len(ys) == 0:
            jb[x] = None; continue
        y0 = ys[0]; y1 = y0
        while y1 + 1 < len(col) and col[y1 + 1] < 90: y1 += 1
        jb[x] = (start + y0, start + y1)
    xs = np.array([x for x in jb if jb[x] and jb[x][1] - jb[x][0] <= 8])
    vals = np.array([jb[x][1] for x in xs], np.float32)
    jbot = {x: float(np.interp(x, xs, vals)) for x in jb}
    rows = {}
    for y in range(int(min(jbot.values())), y_bot):
        lx = [x for x in range(796, 816) if L[y, x] < 90]
        rx = [x for x in range(880, 905) if L[y, x] < 90]
        rows[y] = (min(lx) if lx else None, max(rx) if rx else None)
    return jbot, rows


def neck_region_front(can, jbot, rows, y_bot=545):
    m = np.zeros(can.shape[:2], bool)
    ls = [v[0] for v in rows.values() if v[0]]; rs = [v[1] for v in rows.values() if v[1]]
    Lx, Rx = int(np.median(ls)), int(np.median(rs))
    for y in range(int(min(jbot.values())), y_bot):
        l, r = rows.get(y, (None, None))
        l = (l if l else Lx) - 1; r = (r if r else Rx) + 1
        for x in range(l, r + 1):
            if x in jbot and y > jbot[x]:
                m[y, x] = True
    return m, (Lx, Rx)


def head_scale_front(img, can, s=0.88, anchor=(842.0, 507.0), y_split=470, y_end=541, log=None):
    log = {} if log is None else log
    fig = C.figmask(can, 18)
    zone = np.zeros(fig.shape, bool); zone[30:537, 560:1110] = True
    jbot, rows = neck_column_front(can)
    N, (Lx, Rx) = neck_region_front(can, jbot, rows)
    ext = strand_extents(can, (440, 545), 915, 975, 946)
    S_all = strand_mask(ext)
    S_low = S_all.copy(); S_low[:y_split] = False
    S_join = S_all.copy(); S_join[:y_split] = False; S_join[y_end:] = False
    H_core = fig & zone & ~N & ~S_low
    # drop specks (background mottling) away from the head; keep thin tips near it
    H_core = keep_head_components(H_core)
    body = (fig | C.dilate(N, 1)) & ~H_core
    body[:440] = False
    body &= ~S_join
    body_rows = np.zeros(fig.shape, bool); body_rows[440:620, 560:1110] = True
    body &= body_rows
    # faint hair wisps below the mask threshold, near the head, travel with it
    wisps = C.figmask(can, 9) & C.dilate(H_core, 20) & zone & ~N & ~S_low & ~body
    # layer alpha: head + its light rim + a little background margin, never body
    Ha = (C.dilate(H_core, 4) | wisps) & ~(body & ~C.dilate(S_join, 0))
    Ha &= ~N
    Ha_f = C.feather(Ha, 0.7) * (~(body & ~S_join)).astype(np.float32)
    Ha_f[~C.dilate(Ha, 1)] = 0
    # 1) rebuild background behind the old head (and the moving strand rows)
    R_fill = (C.dilate(H_core | wisps, 6) | S_join) & ~(body & ~S_join)
    R_fill[537:, :] &= S_join[537:, :]
    known_bg = ~C.dilate(fig, 3)
    roi = (540, 20, 1130, 560)
    out = C.bg_fill(img, R_fill, known_bg, roi, clean_cols=(100, 540), feather_px=2, protect=(body & ~S_join))
    # 2) scaled head layer
    box = (540, 20, 1130, 560)
    x0, y0, x1, y1 = box
    big_rgb = img.astype(np.float32); big_a = Ha_f
    sub_rgb = big_rgb[y0:y1, x0:x1]; sub_a = big_a[y0:y1, x0:x1]
    # scale_layer works in the sub-image frame: shift anchor
    rgb_s, al_s = scale_layer(sub_rgb, sub_a, s, (anchor[0] - x0, anchor[1] - y0), (0, 0, x1 - x0, y1 - y0))
    A_head = np.zeros(fig.shape, np.float32); A_head[y0:y1, x0:x1] = al_s
    RGB_head = np.zeros(img.shape, np.float32); RGB_head[y0:y1, x0:x1] = rgb_s
    # scaled jaw bottom per neck column
    jaw_new = {}
    for x, yb in jbot.items():
        X, Y = map_pt((x + 0.5, yb + 0.5), s, anchor)
        jaw_new[X] = Y
    kx = np.array(sorted(jaw_new)); ky = np.array([jaw_new[k] for k in kx])
    # neck plate: canon neck column, extended upward (repeat its first clean row) to 6 px above the scaled jaw
    plate = img.astype(np.float32).copy()
    under = np.zeros(fig.shape, np.float32)      # plate drawn under the head layer
    front = np.zeros(fig.shape, np.float32)      # plate drawn over the head layer (hides back hair below the jaw)
    cols = range(Lx - 1, Rx + 2)
    for x in cols:
        yj = float(np.interp(x + 0.5, kx, ky))
        jb = jbot.get(x, jbot[min(jbot, key=lambda k: abs(k - x))])
        ytop_c = int(np.ceil(jb)) + 2
        ystart = int(np.floor(yj)) - 6
        for y in range(min(ystart, ytop_c), 545):
            if y < ytop_c:
                plate[y, x] = img[ytop_c, x]
        under[ystart:545, x] = 1.0
        front[int(np.ceil(yj)) + 2:545, x] = 1.0
    colmask = np.zeros(fig.shape, bool)
    for y in range(400, 545):
        l, r = rows.get(y, (None, None))
        colmask[y, (l if l else Lx) - 1:(r if r else Rx) + 2] = True
    under *= colmask; front *= colmask
    out_f = out.astype(np.float32)
    out_f = out_f * (1 - under[..., None]) + plate * under[..., None]
    A_h = A_head * (1 - front)
    out_f = out_f * (1 - A_h[..., None]) + RGB_head * A_h[..., None]
    # body (neck below the jaw, choker, shoulders, lower strand) back on top, from the input image
    bodyA = np.maximum(body.astype(np.float32), front)
    bodyA[:440] = 0
    src_body = np.where(front[..., None] > 0, plate, img.astype(np.float32))
    out_f = out_f * (1 - bodyA[..., None]) + src_body * bodyA[..., None]
    RGBj, Aj, jinfo = strand_join(img, ext, y_split, y_end, s, anchor)
    out_f = out_f * (1 - Aj[..., None]) + RGBj * Aj[..., None]
    res = np.clip(np.rint(out_f), 0, 255).astype(np.uint8)
    log.update(dict(scale=s, anchor=anchor, neck_cols=(Lx, Rx), strand=jinfo,
                    crown_before=int(np.where(fig[:600, 560:1110].any(1))[0].min())))
    return res, log


# ------------------------------------------------------------------ his-left (profile)
PROFILE = dict(
    # neck above the choker (canon coords): jaw-shadow edge, under the earlobe, back hair, nape, choker top, throat
    neck_poly=[(787, 486), (800, 479), (812, 466), (825, 453), (838, 439), (848, 426), (858, 428), (868, 437),
               (877, 444), (881, 462), (888, 478), (899, 485), (906, 488.5), (908, 492), (806, 521), (800, 514), (793, 505), (786, 494)],
    # body: the choker, the neck below it, shoulders (everything below this line stays canon)
    body_poly=[(600, 548), (782, 548), (799, 514), (900, 485.5), (927, 485.5), (927, 499), (928.3, 502), (929, 504), (930, 506), (931.5, 508), (932.5, 510), (933.5, 515), (1010, 610), (1010, 760), (600, 760)],
    # canon throat outline centre per row (measured): from the under-jaw corner down to the choker
    throat=dict(corner=(794.0, 493.0), bottom=(803.0, 514.0),
                rows_x=[(494, 795), (496, 796), (498, 797), (500, 798), (502, 799), (504, 800), (506, 800.5),
                        (508, 801), (510, 802), (512, 803), (514, 803)], x_fade=(3, 15), rows=(478, 515)),
)


def keep_head_components(H, big=200, near=12):
    """Keep large components, plus small ones (thin hair tips, specks of outline) lying within `near` px of them."""
    lab, n = ndi.label(H); sz = ndi.sum(H, lab, range(1, n + 1))
    main = np.isin(lab, np.where(sz > big)[0] + 1)
    nearby = C.dilate(main, near)
    small_ids = [i + 1 for i in range(n) if sz[i] <= big]
    keep = main.copy()
    if small_ids:
        sm = np.isin(lab, small_ids) & nearby
        keep |= sm
    return keep


def poly_mask(pts, shape=(C.H, C.W)):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m > 0


def head_scale_hisleft(img, can, s=0.88, anchor=(840.0, 490.0), y_split=470, y_end=512, log=None):
    log = {} if log is None else log
    fig = C.figmask(can, 18)
    zone = np.zeros(fig.shape, bool); zone[30:560, 560:1110] = True
    Npoly = poly_mask(PROFILE['neck_poly'])
    Bpoly = poly_mask(PROFILE['body_poly'])
    # under the ear, split hair from neck by colour (hair is violet, B > G; neck skin and its shadow are
    # warm, B < G): the neck and its cast shadow stay on the plate, every hair pixel goes with the head
    canI = can.astype(np.int16)
    ear_box = np.zeros(fig.shape, bool); ear_box[440:488, 860:932] = True
    gy_, gx_ = np.mgrid[0:fig.shape[0], 0:fig.shape[1]]
    xr = np.interp(gy_, [440, 451, 452, 482, 484, 488], [887, 888, 902, 911, 912, 913])
    neck_side = ear_box & (gx_ < xr - 1)                   # left of the main back-hair outline: neck behind
    hairX = neck_side & fig & (((canI[..., 2] - canI[..., 1]) >= 3) | ((C.lum(can) < 70) & (gy_ < 484)))
    hairX = C.dilate(hairX, 1) & neck_side & fig & ((canI[..., 2] - canI[..., 1] >= -2) | (C.lum(can) < 150))
    # the strand's dark tip outline is warm, not violet: catch it as the darker pixels hugging the strand on lit skin
    Lc_ = C.lum(can)
    lit_nb = cv2.medianBlur(np.clip(Lc_, 0, 255).astype(np.uint8), 9) > 175
    hairX |= C.dilate(hairX, 2) & (Lc_ < 192) & lit_nb & neck_side & fig
    neckX = neck_side & fig & ~Bpoly
    strand_on_plate = hairX & ~Bpoly                       # the hanging strand tip drawn over the neck
    Npoly = (Npoly | neckX)
    ext = strand_extents(can, (440, 560), 798, 845, 820)
    S_all = strand_mask(ext)
    S_low = S_all.copy(); S_low[:y_split] = False
    S_join = S_low.copy(); S_join[y_end:] = False
    N = Npoly & ~S_all
    S_over = S_all & (C.dilate(Npoly, 2) | Bpoly)          # strand pixels lying over neck/choker (not over background)
    S_over[y_end:] = False
    H_core = fig & zone & ~Npoly & ~Bpoly & ~S_low
    H_core |= (S_all & ~S_low & zone)                       # the upper strand belongs to the head layer
    H_core |= strand_on_plate
    H_core = keep_head_components(H_core)
    body = (Bpoly | Npoly) & ~S_join
    # 1) plate: remove the strand from the neck/choker behind it (inpaint), then move the throat line so it
    #    starts at the scaled under-jaw corner and still meets the choker where it did
    base = img.copy()
    inp = C.dilate(S_over, 1) & (Npoly | Bpoly | C.dilate(Npoly, 3))
    inp[y_end:] = False                                   # never touch the unchanged strand rows
    inp |= C.dilate(strand_on_plate, 1) & Npoly
    inp_mask = inp.astype(np.uint8) * 255
    base = cv2.inpaint(base, inp_mask, 4, cv2.INPAINT_TELEA)
    th = PROFILE['throat']
    nx, ny = map_pt(th['corner'], s, anchor)
    bx, by = th['bottom']
    r0, r1 = th['rows']
    x0w, x1w = 760, 840
    gy, gx = np.mgrid[r0:r1, x0w:x1w].astype(np.float32)
    ry = np.array([p[0] for p in th['rows_x']], np.float32); rx = np.array([p[1] for p in th['rows_x']], np.float32)
    x_old = np.interp(gy, ry, rx)
    x_new = nx + (bx - nx) * np.clip((gy - ny) / (by - ny), 0, 1)
    dxrow = np.clip(x_new - x_old, 0, None)
    d_top = float(np.interp(ny, ry, rx)); d_top = float(nx - th['corner'][0])
    fade = np.clip(1 - (gx - (x_old + th['x_fade'][0])) / float(th['x_fade'][1] - th['x_fade'][0]), 0, 1)
    dx = (dxrow * fade).astype(np.float32); dy = np.zeros_like(dx)
    from warp import remap_roi
    base = remap_roi(base, (x0w, r0, x1w, r1), dx, dy)
    Nw = cv2.remap(N.astype(np.float32), (gx - dx).astype(np.float32), gy, cv2.INTER_LINEAR)
    N2 = N.copy(); N2[r0:r1, x0w:x1w] = Nw > 0.5
    # 2) background behind the old head
    wisps = C.figmask(can, 9) & C.dilate(H_core, 20) & zone & ~Npoly & ~Bpoly & ~S_low
    R_fill = C.dilate(H_core | wisps, 6) & ~(N2 | Bpoly) & ~C.dilate(S_over, 1)
    R_fill |= (S_join & ~(C.dilate(Npoly, 2) | Bpoly))
    # the strip the throat line moved away from becomes background
    strip = np.zeros(fig.shape, bool); strip[r0:r1, x0w:x1w] = (N[r0:r1, x0w:x1w] & ~(Nw > 0.5))
    R_fill |= strip & ~Bpoly
    known_bg = ~C.dilate(fig, 3)
    roi = (540, 20, 1130, 600)
    protect = (N2 | Bpoly) & ~R_fill
    out = C.bg_fill(base, R_fill, known_bg, roi, clean_cols=(100, 540), feather_px=2, protect=protect)
    # outside the plate/body, everything else in the zone outside R_fill is unchanged canon (background)
    # 3) scaled head layer over everything
    Ha = (C.dilate(H_core, 4) | wisps) & ~(Bpoly & ~C.dilate(H_core, 1))
    # behind the ear, the layer's margin must not carry the choker's top edge up with the hair
    nape_m = np.zeros(fig.shape, bool); nape_m[470:530, 870:960] = True
    Ha &= ~(nape_m & Npoly & ~C.dilate(H_core, 1) & (C.lum(can) < 190))
    Ha &= ~(ear_box & Npoly & ~C.dilate(H_core, 1))
    Ha_f = C.feather(Ha, 0.7); Ha_f[~C.dilate(Ha, 1)] = 0
    x0, y0, x1, y1 = (540, 20, 1130, 600)
    rgb_s, al_s = scale_layer(img[y0:y1, x0:x1].astype(np.float32), Ha_f[y0:y1, x0:x1], s,
                              (anchor[0] - x0, anchor[1] - y0), (0, 0, x1 - x0, y1 - y0))
    out_f = out.astype(np.float32)
    A_head = np.zeros(fig.shape, np.float32); A_head[y0:y1, x0:x1] = al_s
    # behind the ear the layer's light background margin must not land on the neck/choker plate:
    # there, only actual hair (not its halo or margin) is drawn
    Lc = C.lum(can)
    H_hair = H_core & (Lc < 135)
    _, al_h = scale_layer(img[y0:y1, x0:x1].astype(np.float32), C.feather(H_hair, 0.7)[y0:y1, x0:x1], s,
                          (anchor[0] - x0, anchor[1] - y0), (0, 0, x1 - x0, y1 - y0))
    A_hair = np.zeros(fig.shape, np.float32); A_hair[y0:y1, x0:x1] = np.clip(al_h, 0, 1)
    nape = np.zeros(fig.shape, bool); nape[470:530, 880:960] = True
    on_plate = nape & C.dilate(Bpoly, 1)
    A_head = np.where(on_plate, np.minimum(A_head, A_hair), A_head)
    RGB_head = np.zeros(img.shape, np.float32); RGB_head[y0:y1, x0:x1] = rgb_s
    out_f0 = out_f.copy()
    out_f = out_f * (1 - A_head[..., None]) + RGB_head * A_head[..., None]
    # where the hair now ends over the dark choker, its soft edge must read as the hair's dark outline,
    # not as a lighter seam: take the darker of the plain blend and an outline-coloured blend
    edge = on_plate & (A_head > 0.02) & (A_head < 0.98)
    outline = np.median(can[478:484, 908:911].reshape(-1, 3), axis=0).astype(np.float32)
    ob = out_f0 * (1 - A_head[..., None]) + outline * A_head[..., None]
    out_f = np.where(edge[..., None] & (C.lum(out_f0) < 60)[..., None], np.minimum(out_f, ob), out_f)
    # 4) the lower strand, re-joined
    RGBj, Aj, jinfo = strand_join(img, ext, y_split, y_end, s, anchor)
    out_f = out_f * (1 - Aj[..., None]) + RGBj * Aj[..., None]
    res = np.clip(np.rint(out_f), 0, 255).astype(np.uint8)
    # a thin strip between the (moved) back hair and the choker's back end would show background:
    # fill it from its surroundings (hair/choker shadow)
    # any figure-interior pixel behind the ear that ended up neither hair nor plate (a thin seam between the
    # moved hair and the choker top) gets the hair outline colour, so the hair simply meets the choker
    band = poly_mask([(880, 476), (940, 476), (940, 490), (880, 492)])
    gap = band & R_fill & (A_head < 0.5) & (Aj < 0.5) & C.dilate(Bpoly, 2) & C.dilate(A_head > 0.5, 2)
    if gap.any():
        dark = np.median(can[478:484, 908:911].reshape(-1, 3), axis=0).astype(np.float32)
        gm = C.feather(gap, 0.6)
        res = np.clip(np.rint(res * (1 - gm[..., None]) + dark * gm[..., None]), 0, 255).astype(np.uint8)
    log['nape_seam_px'] = int(gap.sum())
    log.update(dict(scale=s, anchor=anchor, strand=jinfo, throat_top_new=(round(nx, 1), round(ny, 1)),
                    throat_shift_top=round(d_top, 1)))
    dbg = dict(N=N, Npoly=Npoly, Bpoly=Bpoly, H_core=H_core, R_fill=R_fill, S_all=S_all, S_over=S_over, A_head=A_head, Aj=Aj, N2=N2)
    return res, log, dbg
