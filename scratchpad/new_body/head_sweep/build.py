#!/usr/bin/env python3
"""Head-size sweep for Taylor (DECISIONS FN). Code only: numpy / scipy / OpenCV / PIL.

The head piece (hair incl. every lock, skull, face, ears, earrings, face piercings) is scaled as ONE rigid
piece by s about the chin/neck pivot (Lanczos). Everything below the neck is kept pixel-identical. The neck
between the jaw and the choker is rebuilt, the sticker outline is regenerated, and above s=1.2 the head's ink
lines are thinned back toward the body's line weight (face features protected).

Rerun on another master (e.g. the cleaned 2x master):
    python3 build.py --src /path/master.png --out /path/outdir
Reference landmarks are given in the 1936 px wide frame of final_E2_MB and scaled by (master width / 1936);
every landmark the transform depends on (pivot, strap top, neck lines, skull top, soles, ring width/colour)
is then re-measured from the master itself.
"""
import argparse, json, os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DEFAULT = os.path.normpath(os.path.join(HERE, '..', 'detail', 'mouth', 'final_E2_MB.png'))
REF_W = 1936.0
VARIANTS = [('h08', 1.08), ('h16', 1.16), ('h21', 1.211), ('h32', 1.32), ('h44', 1.44), ('hog', 1.534)]

# Reference hints (final_E2_MB frame). All are refined from the image.
REF = dict(
    cx=950.0,                 # face / neck centre line
    jaw_rows=(479, 490),      # rows where both jaw lines are clear of the neck lines
    neck_box=(880, 1030, 425),  # x0, x1, y0 of the box holding the visible neck under the jaw
    skull_rows=(177, 378), skull_dx=(60, 145),  # shaved-side cranium edge used for the circle fit
    lock_xmax=868, lock_ymax=534,  # left locks hanging below the strap top (connected to the head)
    protect=[  # face features kept exactly "the same, just bigger" (no line thinning); x0,y0,x1,y1
        (852, 270, 1070, 382),    # brows, lashes, eyes, brow piercing
        (858, 352, 1062, 412),    # freckles, nose, blush
        (893, 398, 1008, 458),    # mouth, fangs
        (832, 388, 878, 470),     # left earring
        (1036, 380, 1078, 452),   # right earring
    ],
    head_line_box=(700, 60, 1120, 480),
    body_line_boxes=[(330, 700, 640, 1250), (1260, 700, 1580, 1250)],  # forearms / upper arms (skin lines)
)


def sc(v, k):
    if isinstance(v, (tuple, list)):
        return type(v)(sc(a, k) for a in v)
    return v * k


# ----------------------------------------------------------------------------------------------- masks
def figure_masks(T):
    """bg / fig / ring band / interior, the T5 method (BUILD.md)."""
    g = T.mean(2)
    dark = g < 45
    lab, _ = ndi.label(dark)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    sat = T.max(2) - T.min(2)
    # enclosed background pockets (e.g. between a lock, the neck and the shoulder): dark regions whose
    # boundary is mostly sticker-outline grey count as background, not figure
    greyring = (np.abs(g - 170) <= 14) & (sat <= 12)
    objs = ndi.find_objects(lab)
    for i, sl in enumerate(objs, start=1):
        if sl is None or i in border:
            continue
        sl2 = (slice(max(sl[0].start - 2, 0), sl[0].stop + 2), slice(max(sl[1].start - 2, 0), sl[1].stop + 2))
        comp = lab[sl2] == i
        n = comp.sum()
        if n < 30:
            continue
        rim = ndi.binary_dilation(comp, iterations=2) & ~comp
        gv = g[sl2][comp]
        if greyring[sl2][rim].mean() > 0.35 and gv.mean() < 22 and gv.std() < 5:
            bg[sl2] |= comp
    fig = ndi.binary_fill_holes(~np.isin(lab, list(border))) & ~bg
    d = ndi.distance_transform_edt(fig)
    ringlike = (np.abs(g - 170) <= 4) & (sat <= 4) & (d < 10)
    # outline band: near the edge AND outline-coloured (neutral grey), so thin dark/coloured protrusions such as
    # lock tips keep their own pixels; the outermost anti-aliased rim and exact outline grey are band too
    ringcol = (sat <= 16) & (g >= 60) & (g <= 222)
    band = (fig & (d <= 5.5) & ringcol) | (fig & (d <= 1.5) & (sat <= 16)) | (fig & ringlike)
    lb_, _ = ndi.label(band)
    keepb = set(np.unique(lb_[fig & (d <= 1.5)])) - {0}
    band = np.isin(lb_, list(keepb))
    aa = ndi.binary_dilation(band) & fig & ~band & (g > 90) & (sat <= 12)
    band |= aa
    inn = fig & ~band
    inn = ndi.binary_opening(inn, iterations=1) | (inn & (d > 8))
    return g, bg, fig, band, inn


def ring_stats(T, fig, inn, bg):
    """Grey level and width of the sticker outline, measured below the head (rows 30-95%).
    Width = outline coverage mass / outline centre-line length (anti-aliasing counted)."""
    from skimage.morphology import skeletonize
    H = T.shape[0]
    r0, r1 = int(H * 0.3), int(H * 0.95)
    g = T.mean(2)[r0:r1]
    sat = (T.max(2) - T.min(2))[r0:r1]
    band = (fig & ~inn)[r0:r1]
    core = band & (sat <= 6) & (g > 120)
    grey = float(np.median(g[core]))
    bgl = float(np.median(T.mean(2)[bg]))
    # width: redraw the outline around the interior with the same generator at trial widths and keep the
    # width that reproduces the original outline pixels best
    Mk = inn[r0:r1]
    M2 = cv2.resize(Mk.astype(np.float32), (Mk.shape[1] * 2, Mk.shape[0] * 2), interpolation=cv2.INTER_LINEAR) > 0.5
    dout = ndi.distance_transform_edt(~M2) / 2.0
    zone = ndi.binary_dilation(band, iterations=2) & ~Mk
    best = None
    sc_ = T.shape[1] / REF_W
    for w in np.arange(3.5, 7.01, 0.25) * sc_:
        ra = cv2.resize(((dout > 0) & (dout <= w)).astype(np.float32), (Mk.shape[1], Mk.shape[0]), interpolation=cv2.INTER_AREA)
        err = np.abs(g[zone] - (bgl * (1 - ra[zone]) + grey * ra[zone])).mean()
        if best is None or err < best[1]:
            best = (float(w), float(err))
    return grey, best[0], bgl


# ----------------------------------------------------------------------------------------------- landmarks
def dark_minima(prof, x0, lo, hi, thr=130):
    seg = prof[lo - x0:hi - x0]
    i = int(np.argmin(seg))
    if seg[i] > thr:
        return None
    j = i + lo - x0
    if 0 < j < len(prof) - 1:
        a, b, c = prof[j - 1], prof[j], prof[j + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den > 1e-6 else 0.0
        off = float(np.clip(off, -0.5, 0.5))
    else:
        off = 0.0
    return x0 + j + off


def find_landmarks(T, g, fig, inn, k):
    cx0 = REF['cx'] * k
    r0, r1 = [int(round(v * k)) for v in REF['jaw_rows']]
    x0 = int(cx0 - 90 * k); x1 = int(cx0 + 90 * k)
    L, R = [], []
    for y in range(r0, r1 + 1):
        prof = g[y, x0:x1].astype(float)
        prof = ndi.uniform_filter1d(ndi.uniform_filter1d(prof, 3), 1)
        # neck lines bound the search: the outermost dark runs; the jaw minima lie between them
        l = dark_minima(prof, x0, int(cx0 - 38 * k), int(cx0 - 4 * k))
        r = dark_minima(prof, x0, int(cx0 + 4 * k), int(cx0 + 52 * k))
        if l is not None: L.append((y, l))
        if r is not None: R.append((y, r))
    L = np.array(L); R = np.array(R)
    bl = np.polyfit(L[:, 0], L[:, 1], 1); br = np.polyfit(R[:, 0], R[:, 1], 1)
    # x = a*y + b on both lines: intersection
    yi = (br[1] - bl[1]) / (bl[0] - br[0]); xi = bl[0] * yi + bl[1]
    resL = np.abs(np.polyval(bl, L[:, 0]) - L[:, 1]).mean(); resR = np.abs(np.polyval(br, R[:, 0]) - R[:, 1]).mean()
    # strap top on the centre line: first strap-dark row under the chin skin
    cxi = int(round(xi))
    col = g[int(400 * k):int(560 * k), cxi - 1:cxi + 2].mean(1)
    ys = np.arange(int(400 * k), int(560 * k))
    i = np.where((col[:-2] < 90) & (col[1:-1] < 90) & (col[2:] < 90))[0][0]
    # sub-pixel crossing at the midpoint between skin above and strap
    hi_v = col[max(i - 4, 0)]; lo_v = col[i + 2]; mid = (hi_v + lo_v) / 2
    j = i
    while j > 0 and col[j - 1] < mid: j -= 1
    strap_top = ys[j] - (mid - col[j]) / (col[j - 1] - col[j] + 1e-6) if j > 0 else ys[j]
    # DM chin convention: the jaw lines converge at the strap's top edge; the chin is taken midway between the
    # visible chin/strap edge on the centre line and the extrapolated crossing of the two jaw lines.
    chin = (float(strap_top) + float(yi)) / 2.0
    return dict(pivot=(float(xi), chin), jaw_cross=(float(xi), float(yi)), jaw_left=dict(slope=float(bl[0]), points=len(L), mean_resid=float(resL)),
                jaw_right=dict(slope=float(br[0]), points=len(R), mean_resid=float(resR)), strap_top=float(strap_top))


def skull_top(inn, cx, rows, dxr):
    """Circle fit to the outer edge of the cranium on the shaved side, centre held on the centre line."""
    pts = []
    for y in range(int(rows[0]), int(rows[1]) + 1):
        seg = inn[y, int(cx + dxr[0]):int(cx + dxr[1])]
        xs = np.where(seg)[0]
        if len(xs) and 0 < xs.max() < len(seg) - 1:   # edge strictly inside the window (no ear / clipped points)
            pts.append((y, cx + dxr[0] + xs.max() + 0.5))
    P = np.array(pts, float)
    yv, xv = P[:, 0], P[:, 1]
    # (x-cx)^2 + y^2 = 2*y*cy + c
    A = np.c_[2 * yv, np.ones_like(yv)]
    bvec = (xv - cx) ** 2 + yv ** 2
    (cy, c), *_ = np.linalg.lstsq(A, bvec, rcond=None)
    r = np.sqrt(c + cy * cy)
    rms = np.sqrt(np.mean((np.hypot(xv - cx, yv - cy) - r) ** 2))
    return float(cy - r), dict(points=len(P), rms=float(rms), centre_y=float(cy), radius=float(r))


def soles(inn, cx):
    H = inn.shape[0]
    cxi = int(round(cx))
    Lb = np.where(inn[:, max(cxi - 400, 0):cxi].any(1))[0].max()
    Rb = np.where(inn[:, cxi:cxi + 400].any(1))[0].max()
    return float(Lb), float(Rb), (Lb + Rb) / 2.0


def outline_bbox(img, thr=45):
    g = img.mean(2)
    dark = g < thr
    lab, _ = ndi.label(dark)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    ys, xs = np.where(~bg)
    return dict(top=int(ys.min()), bottom=int(ys.max()), left=int(xs.min()), right=int(xs.max()))


# ----------------------------------------------------------------------------------------------- line weight
def ink_coverage(img, alpha, R):
    """Coverage (0..1) of thin dark ink lines: luminance valleys narrower than a disk of radius R.
    Pixels outside the piece count as bright, so silhouette contour lines are valleys too."""
    rgb = img.copy()
    out = alpha < 0.5
    rgb[out] = 255.0
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    fp = (xx * xx + yy * yy) <= R * R + 0.5
    closed = np.stack([ndi.grey_closing(rgb[..., c], footprint=fp) for c in range(3)], -1)
    Lp = rgb @ np.array([0.299, 0.587, 0.114]); Lc = closed @ np.array([0.299, 0.587, 0.114])
    D = np.clip(Lc - Lp, 0, None)
    a = np.clip(D / np.maximum(Lc - 22.0, 25.0), 0, 1)
    return a, closed


def line_width(img, alpha, box, R=5, thr=0.5):
    from skimage.morphology import skeletonize
    x0, y0, x1, y1 = [int(v) for v in box]
    a, _ = ink_coverage(img[y0:y1, x0:x1].astype(np.float32), alpha[y0:y1, x0:x1], R)
    m = a > thr
    m = ndi.binary_opening(m, structure=np.ones((2, 2)))
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.where(sizes >= 40)[0])
    sk = skeletonize(keep)
    # width = coverage mass / centre-line length (only well-sampled line pieces)
    cover = a * ndi.binary_dilation(keep, iterations=1)
    return float(cover.sum() / max(sk.sum(), 1)), int(sk.sum())


def thin_lines(rgb, alpha, protect, reduce_px, R):
    """Thin ink lines by reduce_px (total width) without touching protected face features."""
    if reduce_px < 0.4:   # within ~10% of the body weight: leave as is
        return rgb, alpha, 0.0
    a, closed = ink_coverage(rgb, alpha, R)
    SS = 4
    r4 = max(1, int(round(SS * reduce_px / 2.0)))
    H, W = a.shape
    a4 = cv2.resize(a.astype(np.float32), (W * SS, H * SS), interpolation=cv2.INTER_LINEAR)
    yy, xx = np.mgrid[-r4:r4 + 1, -r4:r4 + 1]
    fp = (xx * xx + yy * yy) <= r4 * r4 + 0.5
    e4 = ndi.grey_erosion(a4, footprint=fp)
    ae = cv2.resize(e4, (W, H), interpolation=cv2.INTER_AREA)
    ae = np.minimum(ae, a)
    from skimage.morphology import skeletonize
    # never let a line vanish: its centre line keeps its full coverage (thin lines end up about 1 px)
    sk = skeletonize(a > 0.35)
    ae = np.maximum(ae, a * sk)
    # silhouette contour lines are thinned from the inside only: their outer edge (next to the sticker
    # outline) is kept, so the outline still meets dark ink and the silhouette does not move
    dist_in = ndi.distance_transform_edt(alpha >= 0.5)
    outer = (dist_in <= r4 * 1.0 / SS + 1.0) & (alpha > 0)
    ae = np.maximum(ae, a * outer)
    keep = protect  # 1 = protected
    ae = ae * (1 - keep) + a * keep
    ratio = np.where(a > 0.02, ae / np.maximum(a, 1e-6), 1.0)[..., None]
    out = closed + (rgb - closed) * ratio
    out = np.where((alpha > 0)[..., None], out, rgb)
    return out.astype(np.float32), alpha, r4 * 2.0 / SS


# ----------------------------------------------------------------------------------------------- build
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=SRC_DEFAULT)
    ap.add_argument('--out', default=HERE)
    ap.add_argument('--only', default='')
    args = ap.parse_args()
    OUT = args.out; os.makedirs(os.path.join(OUT, 'check'), exist_ok=True); os.makedirs(os.path.join(OUT, 'work'), exist_ok=True)
    T8 = np.asarray(Image.open(args.src).convert('RGB'))
    T = T8.astype(np.float32)
    H0, W0 = T.shape[:2]
    k = W0 / REF_W
    g, bg, fig, band, inn = figure_masks(T)
    ring_grey, ring_w, bg_level = ring_stats(T, fig, inn, bg)
    LM = find_landmarks(T, g, fig, inn, k)
    px, py = LM['pivot']
    cx = px
    strap_top = LM['strap_top']
    sk, skinfo = skull_top(inn, cx, sc(REF['skull_rows'], k), sc(REF['skull_dx'], k))
    sL, sR, sole = soles(inn, cx)
    head_h = py - sk
    heads0 = (sole - sk) / head_h
    print('pivot', px, py, 'strap top', strap_top, 'skull', sk, skinfo, 'soles', sL, sR, 'heads', heads0)
    print('ring grey', ring_grey, 'width', ring_w)
    YY, XX = np.mgrid[0:H0, 0:W0]

    # ---- old neck (skin + neck lines between the jaw and the strap): skin regions cut off from the face by the jaw line
    nx0, nx1, ny0 = [int(round(v * k)) for v in REF['neck_box']]
    ycut = int(round(strap_top))  # first row that is strap on the centre line
    box = (YY >= ny0) & (YY < ycut) & (XX >= nx0) & (XX < nx1) & inn
    lines = g < 120
    skin = box & ~lines
    lab, n = ndi.label(skin)
    top_ids = set(np.unique(lab[ny0, nx0:nx1])) - {0}   # face skin reaches the top of the box
    neck_skin = skin & ~np.isin(lab, list(top_ids))
    # keep only sizeable regions touching the strap row (the neck sits on the choker)
    lab2, n2 = ndi.label(neck_skin)
    ids = set(np.unique(lab2[ycut - 1, nx0:nx1])) - {0}
    neck_skin = np.isin(lab2, list(ids))
    # neck side lines: per row, the dark run just outside the outermost neck-skin pixel on each side
    side_lines = np.zeros_like(neck_skin)
    side_L, side_R = [], []
    for y in range(ny0, ycut):
        xs = np.where(neck_skin[y])[0]
        if not len(xs):
            continue
        for side, xe, step in (('L', xs[xs < cx].min() if (xs < cx).any() else None, -1),
                               ('R', xs[xs > cx].max() if (xs > cx).any() else None, 1)):
            if xe is None:
                continue
            run = []
            x = xe + step
            while 0 <= x < W0 and g[y, x] < 150 and len(run) < 10 * k:
                run.append(x); x += step
            if len(run) < 2:
                continue
            run = np.array(run)
            wts = np.clip(200 - g[y, run], 1, None)
            (side_L if side == 'L' else side_R).append((y, float(np.average(run, weights=wts))))
            side_lines[y, run] = True
    side_L = np.array(side_L); side_R = np.array(side_R)
    xLb = np.median(side_L[-12:, 1]); xRb = np.median(side_R[-12:, 1])
    dL = cx - xLb; dR = xRb - cx
    # top of each neck side line = highest row of the unbroken vertical run (the jaw corner)
    def top_of(P, xb):
        ok = np.abs(P[:, 1] - xb) <= 3.0 * k
        ys_ = np.sort(P[ok, 0])[::-1]
        t = ys_[0]
        for yv in ys_[1:]:
            if t - yv > 2: break
            t = yv
        return float(t)
    neck_top_L = top_of(side_L, xLb); neck_top_R = top_of(side_R, xRb)
    neck_old = neck_skin | side_lines
    lw_neck = float(side_lines.sum() / max(len(side_L) + len(side_R), 1))
    line_rgb = np.median(T[side_lines & (g < 60)], axis=0)
    print('neck lines dL dR', dL, dR, 'tops', neck_top_L, neck_top_R, 'line px/row/side', lw_neck, 'colour', line_rgb)

    # ---- head piece
    head = inn & (YY < ycut) & ~neck_old
    lockzone = inn & (YY >= ycut) & (YY < REF['lock_ymax'] * k) & (XX < REF['lock_xmax'] * k)
    labl, _ = ndi.label(lockzone | head)
    keep = set(np.unique(labl[head])) - {0}
    head = np.isin(labl, list(keep)) & (head | lockzone)
    # drop tiny islands inside the neck box (bits of jaw-line pixels left between neck regions belong to the head)
    labh, nh = ndi.label(head)
    sz = ndi.sum(head, labh, range(1, nh + 1))
    head = np.isin(labh, 1 + np.where(sz >= 30)[0])
    # chin extension: carry the chin's bottom rows 4 px down under the strap (clipped by the strap later)
    ext = int(round(4 * k))
    chin_cols = np.where(head[ycut - 1, int(cx - 20 * k):int(cx + 20 * k)])[0] + int(cx - 20 * k)
    Text = T.copy(); head_src = head.copy()
    for xcol in chin_cols:
        Text[ycut:ycut + ext, xcol] = T[ycut - 1, xcol]
        head_src[ycut:ycut + ext, xcol] = True
    # ring pixels of the old head (for the peek check)
    ring0 = fig & ~inn
    _, (iy, ix) = ndi.distance_transform_edt(~inn, return_indices=True)
    head_ring = ring0 & head[iy, ix]
    body = inn & ~head & ~neck_old
    np.save(os.path.join(OUT, 'work', 'headmask_src.npy'), head)
    dbg = T8.copy(); dbg[head] = (dbg[head] * 0.5 + np.array([0, 120, 0])).astype(np.uint8)
    dbg[neck_old] = (dbg[neck_old] * 0.5 + np.array([0, 0, 120])).astype(np.uint8)
    Image.fromarray(dbg[:int(620 * k), int(560 * k):int(1240 * k)]).save(os.path.join(OUT, 'work', 'mask_debug.png'))

    # ---- line weights
    hb = sc(REF['head_line_box'], k)
    w_head, n_head = line_width(T, (inn & head).astype(np.float32), hb, R=int(round(5 * k)))
    wb = [line_width(T, (inn & body).astype(np.float32), sc(b, k), R=int(round(6 * k))) for b in REF['body_line_boxes']]
    w_body = float(np.average([w for w, n in wb], weights=[n for w, n in wb]))
    print('line width head', w_head, n_head, 'body', w_body, wb)

    # ---- protect mask (source frame), feathered
    prot = np.zeros((H0, W0), np.float32)
    for b in REF['protect']:
        x0, y0, x1, y1 = [int(round(v * k)) for v in b]
        prot[y0:y1, x0:x1] = 1
    prot = ndi.gaussian_filter(prot, 2 * k)

    # ---- canvas: same top margin for all variants (hog head top + ring + 40 px)
    smax = max(s for _, s in VARIANTS)
    ys_h = np.where(head.any(1))[0]
    top_hog = py - smax * (py - ys_h.min()) - ring_w - 1
    M = int(np.ceil(max(0.0, -top_hog) + 40 * k))
    Hc, Wc = H0 + M, W0
    print('top margin', M, 'canvas', Wc, Hc)

    # background: original background pixels kept, fresh grain where something was removed
    bgv = T[bg & (YY < H0 * 0.98)]
    bg_mean = float(bgv.mean());
    rng = np.random.default_rng(5)
    nz = ndi.gaussian_filter(rng.standard_normal((Hc, Wc)), 0.9)
    patch = T[int(H0 * 0.4):int(H0 * 0.4) + 80, 10:90].mean(2)
    nz = nz / nz.std() * float(ndi.gaussian_filter(patch, 0.9).std() if patch.std() > 0 else 1.2)
    synth = np.repeat(np.clip(np.round(bg_mean + nz), 0, 255)[..., None], 3, 2).astype(np.float32)
    base_bg = synth.copy()
    base_bg[M:][bg] = T[bg]

    def ring_from_mask(Mk):
        M2 = cv2.resize(Mk.astype(np.float32), (Wc * 2, Hc * 2), interpolation=cv2.INTER_LINEAR) > 0.5
        dout = ndi.distance_transform_edt(~M2) / 2.0
        r2 = ((dout > 0) & (dout <= ring_w)).astype(np.float32)
        return cv2.resize(r2, (Wc, Hc), interpolation=cv2.INTER_AREA)

    # now.png: the original on the same canvas
    now = np.repeat(synth[:, :, :1], 3, 2).copy(); now[M:] = T
    Image.fromarray(np.clip(np.round(now), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'now.png'))

    # body layer (pixel-identical) on the canvas
    body_c = np.zeros((Hc, Wc), bool); body_c[M:] = body
    # neck texture: skin only (lines removed), filled under the face by inpainting, extended upward
    nb_y0 = int(ny0 - 120 * k)
    tex = T8.copy()
    known = neck_skin.copy()
    unk = np.zeros((H0, W0), np.uint8)
    region = (YY >= nb_y0) & (YY < ycut + 3) & (XX >= nx0 - 60 * k) & (XX < nx1 + 60 * k)
    unk[region & ~known] = 255
    # erode skin known area by one px so anti-aliased line edges do not seed the fill
    kn = ndi.binary_erosion(known, iterations=1)
    unk[region & ~kn] = 255
    # inpaint only uses known pixels near the hole boundary; make everything outside the region neutral skin
    skin_med = np.median(T[kn], axis=0)
    tex[~region] = skin_med.astype(np.uint8)
    # per column: copy the topmost known neck pixel upward first (keeps the under-jaw shading per column)
    for xcol in range(int(nx0 - 60 * k), int(nx1 + 60 * k)):
        ysk = np.where(kn[:, xcol])[0]
        if len(ysk):
            yt = ysk.min()
            tex[nb_y0:yt, xcol] = T8[yt + 1 if kn[yt + 1, xcol] else yt, xcol]
            unk[nb_y0:yt, xcol] = 0
    tex = cv2.inpaint(tex, unk, int(round(6 * k)), cv2.INPAINT_TELEA).astype(np.float32)[nb_y0:ycut + 3]
    np.save(os.path.join(OUT, 'work', 'neck_tex.npy'), tex)

    params = dict(src=args.src, size=[W0, H0], scale_from_ref=k, pivot=[px, py], strap_top=strap_top, skull_top=sk,
                  skull_fit=skinfo, soles=[sL, sR, sole], head_px=head_h, heads=heads0, ring_grey=ring_grey, ring_width=ring_w,
                  neck=dict(dL=float(dL), dR=float(dR), top_L=float(neck_top_L), top_R=float(neck_top_R), line_rgb=line_rgb.tolist()),
                  line_width=dict(head=w_head, body=w_body), top_margin=M, canvas=[Wc, Hc], landmarks=LM)
    json.dump(params, open(os.path.join(OUT, 'work', 'params.json'), 'w'), indent=1)

    measures = dict(source=dict(skull_top=sk + M, chin=py + M, sole=sole + M, head_px=head_h, top_to_sole=sole - sk,
                                heads=heads0, outline_bbox=outline_bbox(now)))
    only = set(args.only.split(',')) - {''}
    for name, s in VARIANTS:
        if only and name not in only:
            continue
        out, info = build_variant(name, s, T, Text, head_src, head, body_c, neck_skin, tex, nb_y0, ycut, prot, M, Hc, Wc,
                                  px, py, cx, dL, dR, neck_top_L, neck_top_R, w_head, w_body, line_rgb, ring_w, ring_grey,
                                  base_bg, synth, ring_from_mask, k, bg, fig, head_ring, OUT)
        Image.fromarray(out).save(os.path.join(OUT, name + '.png'))
        # measure on the output
        o = out.astype(np.float32)
        go, bgo, figo, bando, inno = figure_masks(o)
        sk_o, skf = skull_top(inno, cx, (py + M - s * (py - REF['skull_rows'][0] * k), py + M - s * (py - REF['skull_rows'][1] * k)),
                              (REF['skull_dx'][0] * k * s, REF['skull_dx'][1] * k * s))
        sLo, sRo, soleo = soles(inno, cx)
        chin_o = py + M
        hh = chin_o - sk_o
        heads = (soleo - sk_o) / hh
        exp = 1 + (sole - py) / (s * head_h)
        exp_formula = 1 + 6.997 / s
        measures[name] = dict(s=s, skull_top=round(sk_o, 2), chin=round(chin_o, 2), sole=soleo, skull_to_chin_px=round(hh, 2),
                              skull_to_sole_px=round(soleo - sk_o, 2), heads_tall=round(heads, 4),
                              expected_heads_1_plus_6997_over_s=round(exp_formula, 4), expected_from_source=round(exp, 4),
                              miss=round(heads - exp_formula, 4), skull_fit=skf, outline_bbox=outline_bbox(out), **info)
        print(name, json.dumps(measures[name]))
        crops(out, name, px, py, M, OUT, k)
    if not only:
        json.dump(measures, open(os.path.join(OUT, 'measure.json'), 'w'), indent=1)
    else:
        json.dump(measures, open(os.path.join(OUT, 'work', 'measure_partial.json'), 'w'), indent=1)
    crops(np.clip(np.round(now), 0, 255).astype(np.uint8), 'now', px, py, M, OUT, k)


def crops(out, name, px, py, M, OUT, k):
    Hc, Wc = out.shape[:2]
    x0 = int(px - 420 * k); x1 = int(px + 420 * k)
    y0 = 0; y1 = int(py + M + 110 * k)
    Image.fromarray(out[y0:y1, max(x0, 0):min(x1, Wc)]).save(os.path.join(OUT, 'check', name + '_head.png'))
    im = Image.fromarray(out)
    hh = 900; ww = int(round(Wc * hh / Hc))
    im.resize((ww, hh), Image.LANCZOS).save(os.path.join(OUT, 'check', name + '_full_small.jpg'), quality=90)


def build_variant(name, s, T, Text, head_src, head, body_c, neck_skin, tex, nb_y0, ycut, prot, M, Hc, Wc,
                  px, py, cx, dL, dR, ntL, ntR, w_head, w_body, line_rgb, ring_w, ring_grey, base_bg, synth, ring_from_mask,
                  k, bg, fig, head_ring, OUT):
    H0, W0 = T.shape[:2]
    # ---- scale the head piece (premultiplied Lanczos about the pivot)
    ys, xs = np.where(head_src)
    pad = 6
    X0 = int(np.floor(px + s * (xs.min() - px))) - pad; X1 = int(np.ceil(px + s * (xs.max() + 1 - px))) + pad
    Y0 = int(np.floor(py + s * (ys.min() - py))) - pad; Y1 = int(np.ceil(py + s * (ys.max() + 1 - py))) + pad
    box = (px + (X0 - px) / s, py + (Y0 - py) / s, px + (X1 - px) / s, py + (Y1 - py) / s)
    size = (X1 - X0, Y1 - Y0)
    a = head_src.astype(np.float32)

    def rs(ch):
        return np.asarray(Image.fromarray(ch.astype(np.float32), 'F').resize(size, Image.LANCZOS, box=box), np.float32)
    al = np.clip(rs(a), 0, 1)
    rgbp = np.stack([rs(Text[..., c] * a) for c in range(3)], -1)
    rgb = np.where(al[..., None] > 1e-3, rgbp / np.maximum(al[..., None], 1e-3), 0)
    rgb = np.clip(rgb, 0, 255)
    pr = np.clip(np.asarray(Image.fromarray(prot, 'F').resize(size, Image.BILINEAR, box=box), np.float32), 0, 1)
    al[al < 0.02] = 0
    # ---- line weight: scaled head lines are s*w_head; the body's are w_body. Thin above 1.2.
    target = max(w_body, w_head * 1.2)
    reduce_px = s * w_head - target if s > 1.2 else 0.0
    rgb, al, done = thin_lines(rgb, al, pr, reduce_px, R=int(np.ceil(s * w_head / 2 + 2)))
    info = dict(head_line_px_after_scale=round(s * w_head, 2), body_line_px=round(w_body, 2),
                thinning_interior_lines_px=round(done, 2), thinning_silhouette_lines_px=round(done / 2, 2),
                head_interior_line_px_after_thinning=round(s * w_head - done, 2))
    # place on canvas
    HL = np.zeros((Hc, Wc, 3), np.float32); HA = np.zeros((Hc, Wc), np.float32)
    cy0, cy1 = Y0 + M, Y1 + M
    sy0 = max(0, -cy0); sx0 = max(0, -X0)
    HL[cy0 + sy0:cy1, X0 + sx0:X1] = rgb[sy0:, sx0:][:Hc - cy0 - sy0, :Wc - X0 - sx0]
    HA[cy0 + sy0:cy1, X0 + sx0:X1] = al[sy0:, sx0:][:Hc - cy0 - sy0, :Wc - X0 - sx0]
    # the chin sits on the strap: the choker strap stays in front of the carried-down chin rows
    Tc = np.zeros((Hc, Wc, 3), np.float32); Tc[M:] = T
    YY, XX = np.mgrid[0:Hc, 0:Wc]
    chin_zone = (np.abs(XX - cx) < 40 * k) & (YY >= ycut + M) & body_c
    HA[chin_zone] = 0

    # ---- neck: horizontal scale f(y) about the centre line, s at the scaled jaw corner -> 1 at the strap top
    yb = float(ycut)  # base: unchanged at the strap top
    def f_side(y, ytop_old):
        ytop_new = py - s * (py - ytop_old)
        t = np.clip((y - ytop_new) / max(yb - ytop_new, 1.0), 0, 1)
        return 1 + (s - 1) * (1 - t) ** 2, ytop_new
    ys_c = np.arange(Hc, dtype=np.float32) - M   # source-frame row of each canvas row
    fL, ytL = f_side(ys_c, ntL); fR, ytR = f_side(ys_c, ntR)
    lw = w_body  # neck side lines at the body's line weight
    # jaw/neck corner (fix round 2): the old neck line leaned out at its top, so the head piece (cut along it) ends
    # at the jaw corner in a short flat bottom that reaches past the outer edge of the rebuilt line (whose top sits
    # at the base offset times s). That flat bottom is a ledge in the silhouette: a stair-step notch in the outline.
    # Where the jaw contour overhangs the line's outer edge by a ledge (D >= 2.5 px, k-scaled, at the junction row
    # yj = lowest row where the head reaches past the line), the line's outer edge is redrawn from the jaw contour
    # down onto its own path: it leaves the jaw's diagonal at yv (first row above yj where the jaw edge is >= 2 px
    # further out than at yj, i.e. just above the short near-vertical bit at the bottom of the scaled corner) along
    # the chord, and joins the base path at ye with the base path's slope (cubic Hermite, no kink; the base path's own
    # kink at the scaled jaw corner, vertical above / flaring below, falls inside the eased stretch). Rows above yv
    # keep that offset and are under the head. The line is one stroke from the jaw ink down the neck, and the
    # silhouette turns from the jaw into the neck as one concave curve.
    def corner_offset(side, ytop_new, f_arr):
        sgn = -1 if side == 'L' else 1
        d = dL if side == 'L' else dR
        res = []
        for yc in range(int(np.floor(ytop_new + M)) + 4, int(ytop_new + M - 40 * k), -1):
            xc_ = cx + sgn * d * f_arr[yc]
            xo_ = xc_ + sgn * lw / 2
            x = int(round(xc_)); row = HA[yc]
            if row[x] < 0.5:
                continue
            while row[x + sgn] >= 0.5:
                x += sgn
            e = x + sgn * (0.5 + row[x + sgn])     # sub-pixel outer edge of the head on this row
            res.append((yc, float(sgn * (e - xo_)), float(e)))
        off = np.zeros(Hc, np.float32)
        ij = [i for i, r in enumerate(res) if r[1] > 1.0 * k]
        if not ij or res[ij[0]][1] < 2.5 * k:
            return off, None
        yj, D, ej = res[ij[0]]                     # lowest row where the jaw reaches past the line's outer edge
        yv, ev = yj, ej
        for yc, o, e in res[ij[0] + 1:]:
            if yc < yj - 12 * k:
                break
            if sgn * (e - ej) >= 2.0 * k:
                yv, ev = yc, e
                break
        ob = d * f_arr.astype(np.float64) + lw / 2   # base path of the outer edge (outward distance from cx)
        pv = sgn * (ev - cx)
        Lr = max(2.5 * D, max(ytop_new + M - yj, 0.0) + 1.5 * D)
        ye = int(np.ceil(yj + Lr)); h = float(ye - yv)
        me = float(ob[ye + 1] - ob[ye - 1]) / 2.0
        m0 = float(ob[ye] - pv) / h                  # leave the jaw along the chord
        yy = np.arange(Hc, dtype=np.float64)
        u = np.clip((yy - yv) / h, 0, 1)
        h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h01 = 1 - h00; h10 = u ** 3 - 2 * u ** 2 + u; h11 = u ** 3 - u ** 2
        p = h00 * pv + h10 * h * m0 + h01 * ob[ye] + h11 * h * me
        off = np.where(yy <= yv, pv - ob, np.where(yy >= ye, 0.0, p - ob))   # = pv - d*s - lw/2 above yv (f = s)
        return off.astype(np.float32), dict(row=int(yj), x=round(ej, 2), overhang_px=round(D, 2), leave_jaw_row=int(yv),
                                            leave_jaw_x=round(ev, 2), rejoin_row=int(ye), eased_rows=round(h, 1))
    offL, cjL = corner_offset('L', ytL + 0.0, fL); offR, cjR = corner_offset('R', ytR + 0.0, fR)
    info['neck_corner_ledge'] = dict(L=cjL, R=cjR)

    # jaw/neck join: above its scaled jaw corner each side line is vertical (f = s). It is carried up until the
    # head covers the whole line (HA >= 0.5 across its width), so the neck line starts AT the jaw contour and the
    # small gap between the scaled jaw and the old neck top is neck, not outline (no grey bar in the concave corner).
    def join_top(ytop_new, side):
        off = offL if side == 'L' else offR
        def covered(yc):   # the line's whole width (at this row's corner offset) is under the head
            x_line = cx - dL * s - off[yc] if side == 'L' else cx + dR * s + off[yc]
            xa = int(np.floor(x_line - lw / 2 - 1)); xb = int(np.ceil(x_line + lw / 2))
            return (HA[yc, xa:xb + 1] >= 0.5).all()
        y = int(np.floor(ytop_new + M - 2 * k))
        cj = cjL if side == 'L' else cjR
        if cj is not None:   # a redrawn corner: the line reaches at least the row where it leaves the jaw contour
            y = min(y, cj['leave_jaw_row'] - 1)
        ylim = int(ytop_new + M - 60 * k)
        while y > ylim and not covered(y):
            y -= 1
        return min(float(y - 1 - M), ytop_new - 2 * k)   # source-frame row, one row of overlap under the head
    jtL = join_top(ytL, 'L'); jtR = join_top(ytR, 'R')
    info['neck_join_rows_above_jaw_corner'] = [round(float(ytL - 2 * k - jtL), 1), round(float(ytR - 2 * k - jtR), 1)]
    y_neck0 = int(np.floor(min(jtL, jtR)))
    rows = np.arange(max(y_neck0, nb_y0), ycut + 3)
    # warp texture
    tex_full = np.zeros((H0, W0, 3), np.float32); tex_full[nb_y0:ycut + 3] = tex
    NL = np.zeros((Hc, Wc, 3), np.float32); NA = np.zeros((Hc, Wc), np.float32)
    xcol = np.arange(Wc, dtype=np.float32)
    for y in rows:
        cyr = y + M
        f_l = fL[cyr]; f_r = fR[cyr]
        f = np.where(xcol < cx, f_l, f_r)
        xsrc = cx + (xcol - cx) / f
        rowtex = tex_full[y]
        line = np.stack([np.interp(xsrc, np.arange(W0), rowtex[:, c]) for c in range(3)], -1)
        xl = cx - dL * f_l - offL[cyr]; xr = cx + dR * f_r + offR[cyr]
        # coverage of the neck area (to the outer edge of the side lines), anti-aliased
        covL = np.clip(xcol - (xl - lw / 2) + 0.5, 0, 1) * (xcol < cx) * (y >= jtL)
        covR = np.clip((xr + lw / 2) - xcol + 0.5, 0, 1) * (xcol >= cx) * (y >= jtR)
        cov = covL + covR
        # side lines
        dl = np.abs(xcol - xl); dr = np.abs(xcol - xr)
        lc = np.clip(lw / 2 + 0.5 - np.minimum(dl, dr), 0, 1)
        col = line * (1 - lc[:, None]) + line_rgb[None, :] * lc[:, None]
        NL[cyr] = col; NA[cyr] = cov
    # rows below the strap top are the body's (pixel-identical); the neck only fills above it
    NA[ycut + M:] = 0

    # ---- compose
    sil = np.maximum(np.maximum(HA, NA), body_c.astype(np.float32))
    # corner close (fix round 2): at each corner where the line was redrawn, a small grey-level closing of the
    # silhouette (disk r = 2 px, k-scaled), kept within 4r of the point where the line leaves the jaw contour, so the
    # outline is regenerated around one smooth concave turn. Pixels it adds are neck-line ink (CA layer, under the
    # head, over the neck).
    CA = np.zeros((Hc, Wc), np.float32)
    rc = max(2, int(round(2 * k)))
    yy_, xx_ = np.mgrid[-rc:rc + 1, -rc:rc + 1]
    fpc = (xx_ * xx_ + yy_ * yy_) <= rc * rc + 0.5
    for cj in (cjL, cjR):
        if cj is None:
            continue
        yj_, xj_ = cj['leave_jaw_row'], cj['leave_jaw_x']   # the concave turn from the jaw into the neck line
        w_ = 8 * rc
        ya_, yb_ = int(yj_ - w_), int(yj_ + w_ + 1); xa_, xb_ = int(xj_ - w_), int(xj_ + w_ + 1)
        sub = sil[ya_:yb_, xa_:xb_]
        cl = ndi.grey_closing(sub, footprint=fpc)
        gy, gx = np.mgrid[ya_:yb_, xa_:xb_]
        near = np.clip(4 * rc + 1 - np.hypot(gy - yj_, gx - xj_), 0, 1)   # 1 within 4r, feathered 1 px
        add = np.clip(cl - sub, 0, 1) * near
        CA[ya_:yb_, xa_:xb_] = np.maximum(CA[ya_:yb_, xa_:xb_], np.clip(add / np.maximum(1 - sub, 1e-3), 0, 1) * (add > 0.01))
        cj['close_px_added'] = round(float(add.sum()), 2)
    CA[body_c] = 0
    sil = np.maximum(sil, sil + CA * (1 - sil))
    ring_a = ring_from_mask(sil)
    out = base_bg.copy()
    # where the old figure or ring was, but nothing is now: fresh background
    oldfig = np.zeros((Hc, Wc), bool); oldfig[M:] = fig
    out[oldfig] = synth[oldfig]
    out = out * (1 - ring_a[..., None]) + ring_grey * ring_a[..., None]
    out[body_c] = Tc[body_c]
    out = out * (1 - NA[..., None]) + NL * NA[..., None]
    out = out * (1 - CA[..., None]) + line_rgb[None, None, :] * CA[..., None]
    out = out * (1 - HA[..., None]) + HL * HA[..., None]
    # outside the zone the head and neck change, the original pixels (outline included) are kept as they are;
    # the regenerated outline is feathered into the original one where the zone crosses the shoulders
    orig = synth.copy(); orig[M:] = T
    z0 = (HA > 0.01) | (NA > 0.01) | (CA > 0.01)
    z0[M:] |= ndi.binary_dilation(head | head_ring | neck_skin, iterations=2)
    core = ndi.binary_dilation(z0, iterations=int(np.ceil(ring_w + 3)))
    wz = np.maximum(np.clip(ndi.gaussian_filter(ndi.binary_dilation(core, iterations=4).astype(np.float32), 2.0), 0, 1),
                    core.astype(np.float32))
    out = orig * (1 - wz[..., None]) + out * wz[..., None]
    out8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    # body must be pixel-identical where nothing is drawn over it
    free = body_c & (HA == 0) & (NA == 0) & (CA == 0)
    same = (out8[free] == np.asarray(Tc[free], np.uint8)).all(1).mean()
    over = body_c & (HA > 0)
    info['body_pixels_identical'] = float(same)
    info['body_pixels_under_hair'] = int(over.sum())
    # ---- old-head peek check: old head + its ring, not covered by the new head / neck / body
    oh = np.zeros((Hc, Wc), bool); oh[M:] = ndi.binary_dilation(head | head_ring, iterations=2)
    exposed = oh & (HA < 0.02) & (NA < 0.02) & (CA < 0.02) & ~body_c
    go = out8.mean(2)
    ring_ok = ring_a > 0.02
    bad = exposed & ~ring_ok & (np.abs(go - 12.7) > 10)
    info['old_head_exposed_px'] = int(exposed.sum())
    info['old_head_exposed_not_bg_or_ring'] = int(bad.sum())
    np.save(os.path.join(OUT, 'work', name + '_HA.npy'), (HA * 255).astype(np.uint8))
    dbg = np.stack([HA * 255, NA * 255, body_c * 255.0], -1).astype(np.uint8)
    Image.fromarray(dbg[int(M + py - 200 * k):int(M + py + 80 * k), int(cx - 250 * k):int(cx + 250 * k)]).save(os.path.join(OUT, 'work', name + '_layers.png'))
    return out8, info


if __name__ == '__main__':
    main()
