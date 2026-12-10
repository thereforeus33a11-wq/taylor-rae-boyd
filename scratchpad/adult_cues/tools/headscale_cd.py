"""Front head-scale for options C and D: headscale.head_scale_front with three changes that only matter once
the lower face has a new shape (longer chin, flat chin base), i.e. once the scaled jaw no longer lands where the
canon jaw was:
  1. the head layer's bottom edge in the neck columns follows the chin's own dark band (alpha from luminance,
     sub-pixel), instead of a per-column integer cut, so the flattened chin base has no stair-steps;
  2. the neck plate is extended up to the smaller jaw by stretching the top of the canon neck column
     (real texture, smooth), instead of repeating one row (which shows as vertical streaks once the gap is
     more than 1-2 px);
  3. the plate drawn over the head layer (to hide back hair below the jaw) has an anti-aliased top edge, and in
     the neck columns the canon neck is drawn only below the NEW jaw (not from the old jaw line down).
Everything else is headscale.head_scale_front, and it calls HS.scale_layer / HS.map_pt through the module so
the face-warp hook applies."""
import numpy as np, cv2
import canon as C
import headscale as HS


def head_scale_front(img, can, s=0.88, anchor=(842.0, 507.0), y_split=470, y_end=541, log=None, band_alpha=True,
                     stretch_rows=10):
    log = {} if log is None else log
    fig = C.figmask(can, 18)
    zone = np.zeros(fig.shape, bool); zone[30:537, 560:1110] = True
    jbot, rows = HS.neck_column_front(can)
    N, (Lx, Rx) = HS.neck_region_front(can, jbot, rows)
    ext = HS.strand_extents(can, (440, 545), 915, 975, 946)
    S_all = HS.strand_mask(ext)
    S_low = S_all.copy(); S_low[:y_split] = False
    S_join = S_all.copy(); S_join[:y_split] = False; S_join[y_end:] = False
    H_core = fig & zone & ~N & ~S_low
    H_core = HS.keep_head_components(H_core)
    body = (fig | C.dilate(N, 1)) & ~H_core
    body[:440] = False
    body &= ~S_join
    body_rows = np.zeros(fig.shape, bool); body_rows[440:620, 560:1110] = True
    body &= body_rows
    wisps = C.figmask(can, 9) & C.dilate(H_core, 20) & zone & ~N & ~S_low & ~body
    Ha = (C.dilate(H_core, 4) | wisps) & ~(body & ~C.dilate(S_join, 0))
    Ha &= ~N
    Ha_f = C.feather(Ha, 0.7) * (~(body & ~S_join)).astype(np.float32)
    Ha_f[~C.dilate(Ha, 1)] = 0
    if band_alpha:
        # (1) in the neck columns the layer's bottom edge is a smooth sub-pixel curve 3.5 px below the chin's dark
        # band (jbot smoothed along x), so the band keeps its own drawn lower edge and the seam with the plate
        # lies in flat neck tone; no per-column integer steps survive the flat-chin spread
        xs = np.arange(Lx - 1, Rx + 2)
        jv = np.array([jbot.get(x, jbot[min(jbot, key=lambda k: abs(k - x))]) for x in xs], np.float64)
        pad = 6
        jp = np.concatenate([np.full(pad, jv[0]), jv, np.full(pad, jv[-1])])
        g = np.exp(-np.arange(-pad, pad + 1) ** 2 / (2 * 2.0 ** 2)); g /= g.sum()
        js = np.convolve(jp, g, mode='same')[pad:-pad]
        js = np.maximum(js, jv)                           # never cut into the band
        for x, yb in zip(xs, js):
            r0 = int(np.floor(yb)) - 2; r1 = int(np.ceil(yb)) + 6
            yy = np.arange(r0, r1)
            Ha_f[r0:r1, x] = np.clip(yb + 4.0 - yy, 0, 1)
        Ha_f = Ha_f.astype(np.float32)
    R_fill = (C.dilate(H_core | wisps, 6) | S_join) & ~(body & ~S_join)
    R_fill[537:, :] &= S_join[537:, :]
    known_bg = ~C.dilate(fig, 3)
    roi = (540, 20, 1130, 560)
    out = C.bg_fill(img, R_fill, known_bg, roi, clean_cols=(100, 540), feather_px=2, protect=(body & ~S_join))
    box = (540, 20, 1130, 560)
    x0, y0, x1, y1 = box
    big_rgb = img.astype(np.float32); big_a = Ha_f
    sub_rgb = big_rgb[y0:y1, x0:x1]; sub_a = big_a[y0:y1, x0:x1]
    rgb_s, al_s = HS.scale_layer(sub_rgb, sub_a, s, (anchor[0] - x0, anchor[1] - y0), (0, 0, x1 - x0, y1 - y0))
    A_head = np.zeros(fig.shape, np.float32); A_head[y0:y1, x0:x1] = al_s
    RGB_head = np.zeros(img.shape, np.float32); RGB_head[y0:y1, x0:x1] = rgb_s
    jaw_new = {}
    for x, yb in jbot.items():
        X, Y = HS.map_pt((x + 0.5, yb + 0.5), s, anchor)
        jaw_new[X] = Y
    kx = np.array(sorted(jaw_new)); ky = np.array([jaw_new[k] for k in kx])
    # (2) neck plate: stretch the top `stretch_rows` of the canon neck column up to 6 px above the scaled jaw
    plate = img.astype(np.float32).copy()
    under = np.zeros(fig.shape, np.float32)
    front = np.zeros(fig.shape, np.float32)
    imgf = img.astype(np.float32)
    for x in range(Lx - 1, Rx + 2):
        yj = float(np.interp(x + 0.5, kx, ky))
        jb = jbot.get(x, jbot[min(jbot, key=lambda k: abs(k - x))])
        ytop_c = int(np.ceil(jb)) + 2
        ystart = int(np.floor(yj)) - 6
        Lcol = C.lum(img)[:, x]
        yc = ytop_c
        while yc < 545 and Lcol[yc] > 45:
            yc += 1                                            # first choker row in this column
        if ystart < ytop_c:
            yb_ = max(ytop_c + 1, min(ytop_c + stretch_rows, yc - 2))   # never stretch the choker edge
            ys = np.arange(ystart, yb_)
            src = ytop_c + (ys - ystart) * (yb_ - ytop_c) / float(yb_ - ystart)
            i0 = np.floor(src).astype(int); t = (src - i0)[:, None]
            i1 = np.minimum(i0 + 1, yb_)
            plate[ystart:yb_, x] = imgf[i0, x] * (1 - t) + imgf[i1, x] * t
        under[ystart:545, x] = 1.0
        # (3) anti-aliased top edge of the plate drawn over the head layer
        yt = yj + 2.0
        yy = np.arange(int(np.floor(yt)) - 1, 545)
        front[yy, x] = np.clip(yy + 1 - yt, 0, 1)
    colmask = np.zeros(fig.shape, bool)
    for y in range(400, 545):
        l, r = rows.get(y, (None, None))
        colmask[y, (l if l else Lx) - 1:(r if r else Rx) + 2] = True
    under *= colmask; front *= colmask
    out_f = out.astype(np.float32)
    out_f = out_f * (1 - under[..., None]) + plate * under[..., None]
    A_h = A_head * (1 - front)
    out_f = out_f * (1 - A_h[..., None]) + RGB_head * A_h[..., None]
    # inside the neck columns the canon neck is drawn only through `front` (AA top edge under the new jaw):
    # the canon pixels just under the OLD jaw line must not land on the reshaped chin
    body_nc = body.copy()
    cm1 = C.dilate(colmask, 1); cm1[545:] = False
    body_nc &= ~cm1
    bodyA = np.maximum(body_nc.astype(np.float32), front)
    bodyA[:440] = 0
    src_body = np.where(front[..., None] > 0, plate, img.astype(np.float32))
    out_f = out_f * (1 - bodyA[..., None]) + src_body * bodyA[..., None]
    RGBj, Aj, jinfo = HS.strand_join(img, ext, y_split, y_end, s, anchor)
    out_f = out_f * (1 - Aj[..., None]) + RGBj * Aj[..., None]
    res = np.clip(np.rint(out_f), 0, 255).astype(np.uint8)
    log.update(dict(scale=s, anchor=anchor, neck_cols=(Lx, Rx), strand=jinfo,
                    crown_before=int(np.where(fig[:600, 560:1110].any(1))[0].min())))
    return res, log


# ---------------------------------------------------------------------------------------------------------------
# Profile head-scale for C and D: headscale.head_scale_hisleft (copied, helpers called through the module so the
# face-warp hook applies) with one change behind the nape, marked "C/D" below: with a head smaller than B's, the
# canon strand lying over the choker's back end is no longer covered by the moved hair, so a small box there
# (minus the choker) is refilled with background before the head layer goes on, the hair-only alpha rule is not
# applied there, and the dark seam fill is kept to the choker top.
def head_scale_hisleft(img, can, s=0.88, anchor=(840.0, 490.0), y_split=470, y_end=512, log=None,
                       nape_box=(905, 455, 946, 513)):
    log = {} if log is None else log
    fig = C.figmask(can, 18)
    zone = np.zeros(fig.shape, bool); zone[30:560, 560:1110] = True
    Npoly = HS.poly_mask(HS.PROFILE['neck_poly'])
    Bpoly = HS.poly_mask(HS.PROFILE['body_poly'])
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
    ext = HS.strand_extents(can, (440, 560), 798, 845, 820)
    S_all = HS.strand_mask(ext)
    S_low = S_all.copy(); S_low[:y_split] = False
    S_join = S_low.copy(); S_join[y_end:] = False
    N = Npoly & ~S_all
    S_over = S_all & (C.dilate(Npoly, 2) | Bpoly)          # strand pixels lying over neck/choker (not over background)
    S_over[y_end:] = False
    H_core = fig & zone & ~Npoly & ~Bpoly & ~S_low
    H_core |= (S_all & ~S_low & zone)                       # the upper strand belongs to the head layer
    H_core |= strand_on_plate
    H_core = HS.keep_head_components(H_core)
    body = (Bpoly | Npoly) & ~S_join
    # 1) plate: remove the strand from the neck/choker behind it (inpaint), then move the throat line so it
    #    starts at the scaled under-jaw corner and still meets the choker where it did
    base = img.copy()
    inp = C.dilate(S_over, 1) & (Npoly | Bpoly | C.dilate(Npoly, 3))
    inp[y_end:] = False                                   # never touch the unchanged strand rows
    inp |= C.dilate(strand_on_plate, 1) & Npoly
    inp_mask = inp.astype(np.uint8) * 255
    base = cv2.inpaint(base, inp_mask, 4, cv2.INPAINT_TELEA)
    th = HS.PROFILE['throat']
    nx, ny = HS.map_pt(th['corner'], s, anchor)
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
    # C/D: behind the nape, the canon strand over the choker's back end is no longer covered by the smaller
    # head. Everything in a small box there that is not choker becomes background before the head is laid on.
    # Choker kept: top edge y 485, back edge x = 919.5 + 0.47 * (y - 488) (measured on the canon).
    choker_g = (gy_ >= 485) & (gx_ <= 919.5 + 0.47 * (gy_ - 488) + 1.5)
    nape_x = np.zeros(fig.shape, bool)
    bx0, by0, bx1, by1 = nape_box
    nape_x[by0:by1, bx0:bx1] = True
    # the choker's slanted back end: in the canon this edge is really the strand's outline, so it is redrawn
    # as a clean anti-aliased end (coverage from the line above, choker colour), over refilled background
    end_r = (gy_ >= 485) & (gy_ < 508) & (gx_ > 915) & (gx_ < 936)
    x_e = 919.5 + 0.47 * (gy_ - 488) + 0.5
    end_cov = np.clip(x_e - gx_ + 0.5, 0, 1).astype(np.float32) * end_r
    nape_x &= ~choker_g
    nape_x |= end_r & (end_cov < 1)
    log['nape_refill_px'] = int((nape_x & ~R_fill).sum())
    R_fill |= nape_x
    known_bg = ~C.dilate(fig, 3) & ~nape_x
    roi = (540, 20, 1130, 600)
    protect = (N2 | Bpoly) & ~R_fill
    out = C.bg_fill(base, R_fill, known_bg, roi, clean_cols=(100, 540), feather_px=2, protect=protect)
    ch_col = np.median(can[490:505, 898:912].reshape(-1, 3), axis=0).astype(np.float32)   # C/D: choker end
    ch_src = np.where((C.lum(can) < 45)[..., None], can.astype(np.float32), ch_col)
    out = np.clip(np.rint(out * (1 - end_cov[..., None]) + ch_src * end_cov[..., None]), 0, 255).astype(np.uint8)
    # outside the plate/body, everything else in the zone outside R_fill is unchanged canon (background)
    # 3) scaled head layer over everything
    Ha = (C.dilate(H_core, 4) | wisps) & ~(Bpoly & ~C.dilate(H_core, 1))
    # behind the ear, the layer's margin must not carry the choker's top edge up with the hair
    nape_m = np.zeros(fig.shape, bool); nape_m[470:530, 870:960] = True
    Ha &= ~(nape_m & Npoly & ~C.dilate(H_core, 1) & (C.lum(can) < 190))
    Ha &= ~(ear_box & Npoly & ~C.dilate(H_core, 1))
    Ha_f = C.feather(Ha, 0.7); Ha_f[~C.dilate(Ha, 1)] = 0
    x0, y0, x1, y1 = (540, 20, 1130, 600)
    rgb_s, al_s = HS.scale_layer(img[y0:y1, x0:x1].astype(np.float32), Ha_f[y0:y1, x0:x1], s,
                              (anchor[0] - x0, anchor[1] - y0), (0, 0, x1 - x0, y1 - y0))
    out_f = out.astype(np.float32)
    A_head = np.zeros(fig.shape, np.float32); A_head[y0:y1, x0:x1] = al_s
    # behind the ear the layer's light background margin must not land on the neck/choker plate:
    # there, only actual hair (not its halo or margin) is drawn
    Lc = C.lum(can)
    H_hair = H_core & (Lc < 135)
    _, al_h = HS.scale_layer(img[y0:y1, x0:x1].astype(np.float32), C.feather(H_hair, 0.7)[y0:y1, x0:x1], s,
                          (anchor[0] - x0, anchor[1] - y0), (0, 0, x1 - x0, y1 - y0))
    A_hair = np.zeros(fig.shape, np.float32); A_hair[y0:y1, x0:x1] = np.clip(al_h, 0, 1)
    nape = np.zeros(fig.shape, bool); nape[470:530, 880:960] = True
    # C/D: the refilled box is background now (full head alpha there), except the choker end's soft edge
    on_plate = nape & C.dilate(Bpoly, 1) & ~(nape_x & ~(end_cov > 0))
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
    RGBj, Aj, jinfo = HS.strand_join(img, ext, y_split, y_end, s, anchor)
    out_f = out_f * (1 - Aj[..., None]) + RGBj * Aj[..., None]
    res = np.clip(np.rint(out_f), 0, 255).astype(np.uint8)
    # a thin strip between the (moved) back hair and the choker's back end would show background:
    # fill it from its surroundings (hair/choker shadow)
    # any figure-interior pixel behind the ear that ended up neither hair nor plate (a thin seam between the
    # moved hair and the choker top) gets the hair outline colour, so the hair simply meets the choker
    band = HS.poly_mask([(880, 476), (940, 476), (940, 490), (880, 492)])
    gap = band & R_fill & (A_head < 0.5) & (Aj < 0.5) & C.dilate(Bpoly, 2) & C.dilate(A_head > 0.5, 2)
    ch_box = np.zeros(fig.shape, bool); ch_box[by0:by1, bx0 - 30:bx1] = True
    gap &= ~nape_x | (C.dilate(choker_g & ch_box & (C.lum(can) < 40), 2) & (gy_ < 487))   # C/D: choker top seam only
    if gap.any():
        dark = np.median(can[478:484, 908:911].reshape(-1, 3), axis=0).astype(np.float32)
        gm = C.feather(gap, 0.6)
        res = np.clip(np.rint(res * (1 - gm[..., None]) + dark * gm[..., None]), 0, 255).astype(np.uint8)
    log['nape_seam_px'] = int(gap.sum())
    log.update(dict(scale=s, anchor=anchor, strand=jinfo, throat_top_new=(round(nx, 1), round(ny, 1)),
                    throat_shift_top=round(d_top, 1)))
    dbg = dict(N=N, Npoly=Npoly, Bpoly=Bpoly, H_core=H_core, R_fill=R_fill, S_all=S_all, S_over=S_over, A_head=A_head, Aj=Aj, N2=N2)
    return res, log, dbg
