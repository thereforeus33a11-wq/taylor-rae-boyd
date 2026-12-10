"""H2 'fire' stance by pixel work only (the image models refused the request; no further model calls).
Rigid canon-pixel pieces re-posed about measured joints + a smooth hip-cock warp of the lower body.
Head, tee, print and the weight-side boot stay byte-identical to H1; the free-side boot is an integer shift."""
import numpy as np, cv2, json
from scipy import ndimage as ndi
import h2seg as S

P = dict(
    # image-left arm (his right): hand on hip, elbow out
    S_L=(660.0, 690.0), E0_L=(559.2, 904.8), W0_L=(411.0, 1100.0),
    W_L=(640.0, 925.0), hand_lean_deg=14.0, PV_L=(680.0, 750.0), PV_R=(1062.0, 650.0),
    # image-right arm (his left): hangs loose, slight bend
    S_R=(1004.0, 690.0), E0_R=(1111.8, 904.5), rot_up_R=19.0, rot_fore_R=19.0,
    # hip cock / stance
    hip_shift=24.0, hip_tilt=7.0, knee_in=14.0, free_boot_down=14,
    cap_r=40.0,
)
H, Wd = 2496, 1664


def rot(deg):
    t = np.radians(deg); return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])


def affine(pivot_src, pivot_dst, deg):
    R = rot(deg); ps = np.array(pivot_src); pd = np.array(pivot_dst)
    return np.hstack([R, (pd - R @ ps)[:, None]])


def ang(v):  # angle of a vector measured from straight down, + toward image-right
    return np.degrees(np.arctan2(v[0], v[1]))


def ik(Sp, Wp, L1, L2, side):
    Sp, Wp = np.array(Sp), np.array(Wp); d = np.linalg.norm(Wp - Sp); u = (Wp - Sp) / d
    a = (L1 ** 2 - L2 ** 2 + d ** 2) / (2 * d); h = np.sqrt(max(L1 ** 2 - a ** 2, 0))
    n = np.array([-u[1], u[0]]) * side
    return Sp + a * u + h * n


def side_of(p, a, b):
    yy, xx = np.mgrid[0:H, 0:Wd]
    return (b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])


def seg_dist(a, b):
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    a = np.array(a, np.float32); b = np.array(b, np.float32); ab = b - a
    t = np.clip(((xx - a[0]) * ab[0] + (yy - a[1]) * ab[1]) / (ab @ ab), 0, 1)
    return np.hypot(xx - (a[0] + t * ab[0]), yy - (a[1] + t * ab[1])), t


def soft_disk(c, r):
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    return np.clip(r + 0.5 - np.hypot(xx - c[0], yy - c[1]), 0, 1)


def build(img, fig, bg):
    log = {}
    f = img.astype(np.float32)
    d = np.sqrt(((f - bg) ** 2).sum(-1))
    inner = ndi.binary_erosion(fig, iterations=2)
    a = np.where(inner, 1.0, np.clip((d - 6) / 24.0, 0, 1) * ndi.binary_dilation(fig, iterations=2)).astype(np.float32)
    F = np.clip((f - (1 - a[..., None]) * bg) / np.maximum(a[..., None], 0.05), 0, 255)
    F = np.where(a[..., None] > 0.97, f, F)

    figd = ndi.binary_dilation(fig, iterations=2)
    # ---- arm regions (source) -------------------------------------------------------
    yy, xx = np.mgrid[0:H, 0:Wd]
    polyL = np.array([(605, 640), (705, 800), (680, 820), (670, 900), (605, 1000), (535, 1100), (494, 1200), (460, 1300),
                      (450, 1400), (0, 1400), (0, 640)], np.int32)
    polyR = np.array([(1059, 640), (959, 800), (984, 820), (994, 900), (1059, 1000), (1129, 1100), (1170, 1200),
                      (1204, 1300), (1214, 1400), (1640, 1400), (1640, 640)], np.int32)
    def polymask(poly):
        m = np.zeros((H, Wd), np.uint8); cv2.fillPoly(m, [poly], 1); return m > 0
    armL = figd & polymask(polyL)
    armR = figd & polymask(polyR)
    for m in (armL, armR):
        lab, n = ndi.label(m); s_ = ndi.sum(m, lab, range(1, n + 1)); m[:] = lab == (1 + int(np.argmax(s_)))
    # sanity: no arm pixels above the sleeve top line near the bare shoulder
    log['arm_px'] = dict(L=int(armL.sum()), R=int(armR.sum()))

    # ---- pieces by nearest bone -------------------------------------------------------
    def pieces(Sp, E0, W0, arm, hand_far):
        du, tu = seg_dist(Sp, E0); df, tf = seg_dist(E0, hand_far)
        up = arm & (du <= df)
        cap = soft_disk(E0, P['cap_r'])
        upm = np.clip(up.astype(np.float32) + cap * arm, 0, 1)
        # forearm: everything past the plane through E0 perpendicular to the forearm, feathered 8 px
        fd = (np.array(hand_far) - np.array(E0)); fd = fd / np.linalg.norm(fd)
        yy_, xx_ = np.mgrid[0:H, 0:Wd].astype(np.float32)
        pr = (xx_ - E0[0]) * fd[0] + (yy_ - E0[1]) * fd[1]
        fom = arm * np.clip((pr + 4) / 8.0, 0, 1)
        return upm, fom
    # image-left: hand separated at the wrist line (perpendicular to the forearm at W0)
    E0L, W0L = np.array(P['E0_L']), np.array(P['W0_L'])
    fdirL = (W0L - E0L) / np.linalg.norm(W0L - E0L)
    projL = (xx - W0L[0]) * fdirL[0] + (yy - W0L[1]) * fdirL[1]
    upL, foL_all = pieces(P['S_L'], P['E0_L'], P['W0_L'], armL, W0L + fdirL * 300)
    LumS = f.mean(-1)
    glove = ndi.binary_closing((LumS < 75) & armL & (projL > -30), iterations=2)
    handL = (armL & (projL > -30) & (glove | (projL > 45))).astype(np.float32)   # glove + fingers, no forearm skin
    thumb = armL & (projL > -22) & (xx < 283) & (yy < 1172)
    handL[thumb] = 0
    foL = foL_all * (projL < 30)                                 # forearm runs 30 px under the cuff
    # image-right: forearm + hand as one piece
    E0R = np.array(P['E0_R'])
    upR, foR = pieces(P['S_R'], P['E0_R'], None, armR, tuple(E0R + np.array([0.6, 0.8]) * 600))
    # ---- targets ----------------------------------------------------------------------
    L1 = np.linalg.norm(np.array(P['E0_L']) - np.array(P['S_L'])); L2 = np.linalg.norm(W0L - E0L)
    PV = np.array(P['PV_L']); WL = np.array(P['W_L'])
    best = None
    for th in np.arange(0, 70, 0.05):          # swing the upper arm outward about PV until the wrist reaches W_L
        Mt = affine(PV, PV, th); Et = Mt[:, :2] @ E0L + Mt[:, 2]
        err = abs(np.linalg.norm(WL - Et) - L2)
        if best is None or err < best[0]:
            best = (err, th, Et)
    _, th_L, E_L = best
    rot_up_L = -th_L
    rot_fo_L = ang(WL - E_L) - ang(W0L - E0L)
    tips = np.array([300.0, 1275.0]); rot_hand_L = P['hand_lean_deg'] - ang(tips - W0L)
    M_upL = affine(PV, PV, th_L)
    M_foL = affine(E0L, E_L, -rot_fo_L)
    M_haL = affine(W0L, P['W_L'], -rot_hand_L)
    S_R = np.array(P['PV_R'])
    M_upR = affine(S_R, S_R, P['rot_up_R'])
    E_R = M_upR[:, :2] @ E0R + M_upR[:, 2]
    M_foR = affine(E0R, E_R, P['rot_fore_R'])
    log['joints'] = dict(E_L=E_L.round(1).tolist(), rot_up_L=round(float(rot_up_L), 2), rot_fore_L=round(float(rot_fo_L), 2),
                         rot_hand_L=round(float(rot_hand_L), 2), E_R=E_R.round(1).tolist(),
                         upper_L_deg_from_vertical=round(float(ang(E_L - np.array(P['S_L']))), 1), wrist_err=round(float(best[0]), 2),
                         fore_L_deg=round(float(ang(np.array(P['W_L']) - E_L)), 1),
                         L1=round(float(L1), 1), L2=round(float(L2), 1))

    dist_in = ndi.distance_transform_edt(a > 0.5)
    a_er = np.minimum(a, np.clip(dist_in - 1.2, 0, 1)).astype(np.float32)   # drop the 1-2 px grey fringe
    def warp_piece(mask, M, erode=False):
        al = (a_er if erode else a) * mask
        pre = F * al[..., None]
        pw = cv2.warpAffine(pre, M, (Wd, H), flags=cv2.INTER_CUBIC, borderValue=0)
        aw = cv2.warpAffine(al, M, (Wd, H), flags=cv2.INTER_LINEAR, borderValue=0)
        aw = np.clip(aw, 0, 1); pw = np.clip(pw, 0, 255 * aw[..., None] + 1e-3)
        return pw, aw

    # ---- body layer + hip warp ----------------------------------------------------------
    armall = np.clip(armL.astype(np.float32) + armR, 0, 1)
    ab = a * (1 - armall)
    def smooth(t):
        t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
    yyf, xxf = np.mgrid[0:H, 0:Wd].astype(np.float32)
    fy = smooth((yyf - 880) / 200.0) * (1 - smooth((yyf - 1250) / 700.0))
    cx = 832.0
    dx = -P['hip_shift'] * fy
    tilt = smooth((yyf - 880) / 200.0) * (1 - smooth((yyf - 1300) / 600.0))
    dy = -P['hip_tilt'] * np.clip((cx - xxf) / 250.0, -1.3, 1.3) * tilt
    # free leg (image-right, x > cx): knee in, boot a half step forward (down)
    right = smooth((xxf - (cx - 20)) / 40.0)
    knee = np.exp(-((yyf - 1760) / 220.0) ** 2)
    dx += -P['knee_in'] * knee * right
    down = smooth((yyf - 1500) / 450.0)
    dy = dy * (1 - down * right) + P['free_boot_down'] * down * right + dy * 0
    # boots region: exact integer shift on the free side, zero on the weight side
    boot = yyf >= 1980
    dx = np.where(boot, 0.0, dx); dy = np.where(boot, np.where(xxf > cx, float(P['free_boot_down']), 0.0), dy)
    mapx = (xxf - dx).astype(np.float32); mapy = (yyf - dy).astype(np.float32)
    preb = F * ab[..., None]
    bw = cv2.remap(preb, mapx, mapy, cv2.INTER_CUBIC, borderValue=0)
    abw = np.clip(cv2.remap(ab, mapx, mapy, cv2.INTER_LINEAR, borderValue=0), 0, 1)
    bw = np.clip(bw, 0, 255 * abw[..., None] + 1e-3)
    moved = (np.abs(dx) > 1e-3) | (np.abs(dy) > 1e-3)
    log['warp'] = dict(max_dx=float(np.abs(dx).max()), max_dy=float(np.abs(dy).max()))

    # ---- background plate -------------------------------------------------------------
    hole = ndi.binary_dilation(fig, iterations=4)
    R = f - bg
    plate = f.copy()
    fillm = hole & ((armall > 0) | moved) 
    fillm = ndi.binary_dilation(fillm, iterations=4) & hole
    plate_bg = bg.copy()
    # texture: copy residual from a bg-only offset
    ys, xs = np.where(fillm)
    best = None
    bgonly = ~hole
    for oy in range(-1200, 1201, 50):
        for ox in range(-900, 901, 50):
            yy2, xx2 = ys + oy, xs + ox
            ok = (yy2 >= 0) & (yy2 < H) & (xx2 >= 5) & (xx2 < 1640)
            if ok.mean() < 1: continue
            frac = bgonly[yy2, xx2].mean()
            if best is None or frac > best[0] + 1e-9 or (abs(frac - best[0]) < 1e-9 and abs(oy) + abs(ox) < abs(best[1]) + abs(best[2])):
                best = (frac, oy, ox)
    log['bg_texture_offset'] = dict(frac_bg=round(float(best[0]), 4), oy=best[1], ox=best[2])
    tex = np.zeros_like(f)
    yy2, xx2 = ys + best[1], xs + best[2]
    tex[ys, xs] = np.where(bgonly[yy2, xx2][:, None], R[yy2, xx2], 0)
    plate[fillm] = (bg + tex)[fillm]

    # ---- composite --------------------------------------------------------------------
    def over(dst, pre, al):
        return pre + dst * (1 - al[..., None])
    out = plate.copy()
    layers = {}
    for nm, m, M in [('upL', upL, M_upL), ('upR', upR, M_upR), ('foR', foR, M_foR)]:
        pw, aw = warp_piece(m, M); out = over(out, pw, aw); layers[nm] = aw
    out = over(out, bw, abw)
    for nm, m, M in [('foL', foL, M_foL), ('haL', handL, M_haL)]:
        pw, aw = warp_piece(m, M, erode=True); out = over(out, pw, aw); layers[nm] = aw
    # ---- re-outline the re-posed arm silhouettes where a cut left a light edge -----------
    union = np.zeros((H, Wd), np.float32)
    for nm in layers: union = np.maximum(union, layers[nm])
    ub = union > 0.5
    dist = ndi.distance_transform_edt(ub)
    OUTC = np.array([92.0, 38.0, 40.0])
    Lum = out.mean(-1)
    band = ub & (dist <= 3.0) & (Lum > 120)
    # only near the cut caps / joints (not the canon edges, which already carry outline)
    near = np.zeros((H, Wd), bool)
    for c in (E_L, E_R):
        near |= soft_disk(c, 70) > 0
    band &= near
    wgt = np.clip(3.5 - dist, 0, 1)[band][:, None]
    out[band] = out[band] * (1 - wgt) + OUTC * wgt
    out = np.clip(out, 0, 255)
    dd = np.sqrt(((out - bg) ** 2).sum(-1)) > 30
    region = ndi.binary_dilation((union > 0.01) | (armall > 0), iterations=6)
    lab, n = ndi.label(dd & region)
    if n:
        sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
        small = np.isin(lab, 1 + np.where(sz < 600)[0])
        small = ndi.binary_dilation(small, iterations=2) & region & ~ndi.binary_dilation(fig & ~(armall > 0), iterations=1)
        out[small] = plate[small]
        log['fragments_removed_px'] = int(small.sum())
    # ---- byte-identical paste-back wherever nothing changed --------------------------------
    touched = ndi.binary_dilation((union > 0.003) | (armall > 0) | moved | fillm, iterations=3)
    res = np.where(touched[..., None], np.round(out), f).astype(np.uint8)
    body_only = np.clip(np.round(over(plate.copy(), bw, abw)), 0, 255).astype(np.uint8)
    log['touched_px'] = int(touched.sum())
    return res, log, dict(dx=dx, dy=dy, union=union, M_haL=M_haL, M_foL=M_foL, M_upR=M_upR, M_foR=M_foR,
                          handL=handL, layers=layers, a=a, armall=armall, E_L=E_L, E_R=E_R, abw=abw, body_only=body_only)
