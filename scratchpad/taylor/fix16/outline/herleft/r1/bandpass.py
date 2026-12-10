"""bandpass.py: one global rim-band pass for a her-left image (P2).

Every skin silhouette contour (ink line bordering the background or the hair) gets ONE rim band inside the line:
  - colour B (176,185,197), the band the re-inks already use;
  - width bw from the contour's facing: 3.0 px on front/lit contours (outward normal to image-left), 4.5 px on
    back/shadow contours, blended smoothly in between; tapered to 0 near junction points and excluded regions;
  - a 1.5 px soft ramp into the skin, rendered from a 4x supersampled distance field (smooth anti-aliased inner edge);
  - old band material beyond the new band (v14's wide whitish / lavender / pink bands, streaks) is refilled with
    the skin found further in along the inward normal (tan boundaries stay crisp);
  - the ink's inner anti-aliasing pixels are re-mixed with the new band colour (linear unmix), the ink itself and
    everything outside the line stay as they are.
Only pixels whose deeper material (first clean pixel along the inward normal) is skin are touched.

band_pass(img, kind, protect, excl, juncs, ...) -> (out float32, change bool, info dict)
"""
import sys

import cv2
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import LUMA, background_model, bilinear, chroma, is_bandlike, luma  # noqa: E402
from silhouette import material_masks  # noqa: E402

BAND = np.array([176.0, 185.0, 197.0])


def _hsv_skin(rgb):
    """skin colour test on an (N,3) float array (same thresholds as silhouette.material_masks)"""
    u8 = np.clip(np.rint(rgb), 0, 255).astype(np.uint8).reshape(-1, 1, 3)
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(np.float32)
    h = hsv[:, 0] * 2.0
    s = hsv[:, 1] / 255.0
    v = hsv[:, 2] / 255.0
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    return (h >= 3) & (h <= 27) & (s >= 0.12) & (s <= 0.80) & (v >= 0.30) & (r > g) & (g > b - 4)


def band_pass(img, protect, excl=None, juncs=(), roi=(600, 440, 1140, 2420), bw_front=3.0, bw_back=4.5, R=1.5,
              B=BAND, zone_max=13.0, ss=4, prot_row=452, xfade=18, only=None, ramp_min=0.0, debug=False,
              bw_map=None, keep=None, hair_seeds=None, hair_poly=None, nodom=None, stop=None, not_outline=None):
    """img float32 HxWx3. protect: bool mask never touched. excl: bool mask where no band is painted (band tapers
    towards it over 10 px). juncs: list of (x, y, r0, r1) points where the band tapers to 0 (r0) .. full (r1).
    only: optional bool mask; pixels outside it are not changed. keep: bool mask of pixels kept as they are
    (features: freckles, wisps ...). bw_map: optional callable (X, Y, nx) -> width override (or NaN)."""
    H, W = img.shape[:2]
    x0, y0, x1, y1 = roi
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    sub = img[y0:y1, x0:x1].astype(np.float64)
    h, w = sub.shape[:2]
    bgm, bgfull, _ = background_model(img)
    bg = bgfull[y0:y1, x0:x1]
    L = luma(sub)
    C = chroma(sub)
    # materials of the current image
    core = L < 60
    weak = L < 110
    lab, n = ndi.label(weak, structure=np.ones((3, 3)))
    has = np.zeros(n + 1, bool)
    has[np.unique(lab[core])] = True
    has[0] = False
    ink = has[lab]
    skin, hair, cloth, _ = material_masks(sub.astype(np.float32), ~bg, ink, np.zeros_like(ink))
    # a broader skin class (the pale untanned skin is yellower than 27 deg): warm, R > G > B, not the red glove /
    # maroon sandal / red print (their G < B)
    u8 = np.clip(np.rint(sub), 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    hh, ssat, vv = hsv[..., 0] * 2.0, hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    r_, g_, b_ = sub[..., 0], sub[..., 1], sub[..., 2]
    skin = (~bg & ~ink & (hh <= 36) & (ssat >= 0.10) & (ssat <= 0.75) & (vv >= 0.25) & (r_ > g_) & (g_ > b_ - 2))
    cloth = cloth & ~skin
    hair = ndi.binary_opening(hair, iterations=1)
    hair0 = hair
    if hair_seeds is not None:   # hair = colour-hair components that hold a seed (pale skin is cut off by its ink line)
        labh, nh = ndi.label(hair0)
        okh = np.zeros(nh + 1, bool)
        for (sx, sy) in hair_seeds:
            if x0 <= sx < x1 and y0 <= sy < y1:
                okh[labh[sy - y0, sx - x0]] = True
        okh[0] = False
        hair = okh[labh]
        if hair_poly is not None:
            hair |= hair0 & hair_poly[y0:y1, x0:x1]
    # outline ink: ink within 6 px of the background or of hair
    nonskin_out = bg | hair | (nodom[y0:y1, x0:x1] if nodom is not None else False)
    d_out = ndi.distance_transform_edt(~nonskin_out)
    O1 = ink & (d_out <= 2.5)
    if not_outline is not None:
        O1 &= ~not_outline[y0:y1, x0:x1]
    O = ink & (ndi.distance_transform_edt(~O1) <= 5.0)
    if not_outline is not None:   # interior lines that end on the outline (creases) are never outline
        O &= ~not_outline[y0:y1, x0:x1]
    foreign = core & ~ndi.binary_dilation(O, iterations=1)
    # 4x supersampled ink of the outline: luma iso-level 100 of the bilinear upsample, restricted near O
    L4 = cv2.resize(L.astype(np.float32), (w * ss, h * ss), interpolation=cv2.INTER_LINEAR)
    Onear = ndi.binary_dilation(O, iterations=1)
    O4 = (L4 < 100) & (cv2.resize(Onear.astype(np.uint8), (w * ss, h * ss), interpolation=cv2.INTER_NEAREST) > 0)
    # distance (px) from the outline ink, with the nearest ink subpixel
    D4, IND = ndi.distance_transform_edt(~O4, return_indices=True)
    D4 = (D4 / ss).astype(np.float32)
    # pixel centres in 4x coords: (i*ss + (ss-1)/2)
    ci = (np.arange(h) * ss + (ss - 1) // 2)
    cj = (np.arange(w) * ss + (ss - 1) // 2)
    Dpix = D4[np.ix_(ci, cj)]
    fy = IND[0][np.ix_(ci, cj)].astype(np.float32) / ss - (ss - 1) / (2.0 * ss)
    fx = IND[1][np.ix_(ci, cj)].astype(np.float32) / ss - (ss - 1) / (2.0 * ss)
    del IND
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # inward normal: from the blurred figure mask (smooth), sign-checked against the foot direction
    fig = (~bg).astype(np.float32)
    G = ndi.gaussian_filter(fig, 5.0)
    gy, gx = np.gradient(G)
    gn = np.hypot(gx, gy) + 1e-9
    nix, niy = gx / gn, gy / gn
    # facing -> band width: smoothed direction from the foot point (outline ink) to the pixel (= inward normal)
    zd = (Dpix > 0) & (Dpix <= zone_max + 2) & ~bg
    dxf, dyf = xx - fx, yy - fy
    dnf = np.hypot(dxf, dyf) + 1e-6
    wt = zd.astype(np.float32)
    ux_s = ndi.gaussian_filter(np.where(zd, dxf / dnf, 0).astype(np.float32), 4.0)
    uy_s = ndi.gaussian_filter(np.where(zd, dyf / dnf, 0).astype(np.float32), 4.0)
    ws_ = ndi.gaussian_filter(wt, 4.0) + 1e-6
    ux_s, uy_s = ux_s / ws_, uy_s / ws_
    un_s = np.hypot(ux_s, uy_s) + 1e-6
    nx_out = -ux_s / un_s
    t = np.clip((nx_out + 0.3) / 0.6, 0, 1)
    bw = bw_front + (bw_back - bw_front) * (t * t * (3 - 2 * t))
    if bw_map is not None:
        o = bw_map(xx + x0, yy + y0, nx_out, -uy_s / un_s)
        bw = np.where(np.isfinite(o), o, bw)
    bw = ndi.gaussian_filter(bw, 2.0)
    # tapers
    tap = np.ones((h, w), np.float32)
    for j in juncs:
        jx, jy, r0, r1 = j[:4]
        fl = j[4] if len(j) > 4 else 0.0
        dj = np.hypot(xx + x0 - jx, yy + y0 - jy)
        tj = np.clip((dj - r0) / max(r1 - r0, 1e-6), 0, 1)
        tap = np.minimum(tap, fl + (1 - fl) * tj)
    if excl is not None:
        ex = excl[y0:y1, x0:x1]
        if ex.any():
            de = ndi.distance_transform_edt(~ex)
            tap = np.minimum(tap, np.clip((de - 1.0) / 10.0, 0, 1))
    tap = tap * tap * (3 - 2 * tap)
    bwe = bw * tap
    Re = np.maximum(R * tap, ramp_min)
    # zone: non-ink pixels near the outline whose straight path to the foot point crosses no foreign ink
    zone = (~ink | (L >= 60)) & (Dpix > 0) & (Dpix <= zone_max) & ~bg
    stop_s = stop[y0:y1, x0:x1] if stop is not None else np.zeros((h, w), bool)
    zone &= ~stop_s
    zy, zx = np.nonzero(zone)
    ok = np.ones(len(zy), bool)
    for s in np.linspace(0.15, 0.95, 9):
        qx = np.rint(zx + (fx[zy, zx] - zx) * s).astype(int)
        qy = np.rint(zy + (fy[zy, zx] - zy) * s).astype(int)
        qx = np.clip(qx, 0, w - 1)
        qy = np.clip(qy, 0, h - 1)
        ok &= ~foreign[qy, qx]
    zone[zy[~ok], zx[~ok]] = False
    zy, zx = np.nonzero(zone)
    # march inward along the normal to the first clean skin pixel beyond the new band (+ residue): S colour
    dirx = (zx - fx[zy, zx])
    diry = (zy - fy[zy, zx])
    dn = np.hypot(dirx, diry)
    # use the foot direction where it is well defined (> 0.6 px away), else the blurred-mask normal
    ux = np.where(dn > 0.6, dirx / np.maximum(dn, 1e-6), nix[zy, zx])
    uy = np.where(dn > 0.6, diry / np.maximum(dn, 1e-6), niy[zy, zx])
    # blend with the smooth normal so the march does not fan out at concave corners
    ux, uy = 0.5 * ux + 0.5 * nix[zy, zx], 0.5 * uy + 0.5 * niy[zy, zx]
    un = np.hypot(ux, uy) + 1e-9
    ux, uy = ux / un, uy / un
    S = np.full((len(zy), 3), np.nan)
    Sd = np.full(len(zy), np.nan)
    mat = np.zeros(len(zy), np.int8)  # 1 skin, 2 other
    need = bwe[zy, zx] + Re[zy, zx] + 0.6
    dcur = Dpix[zy, zx]
    bl_all = is_bandlike(sub.astype(np.float32))
    whit = (L > 200) & (C < 46)
    # local deep-skin reference of the blue excess (B - G): old band material is bluer than the skin next to it
    BGv = sub[..., 2] - sub[..., 1]
    deep = skin & (Dpix >= 9) & (Dpix <= 24) & ~bl_all & ~whit
    num = ndi.gaussian_filter(np.where(deep, BGv, 0.0), 7.0)
    den = ndi.gaussian_filter(deep.astype(np.float64), 7.0)
    BGref = np.where(den > 0.02, num / np.maximum(den, 1e-6), -30.0)
    Lref = np.where(den > 0.02, ndi.gaussian_filter(np.where(deep, L, 0.0), 7.0) / np.maximum(den, 1e-6), 160.0)
    bandmix = (BGv > BGref + 6.0) & (L > Lref - 10.0) & (L > 110)
    skip = bl_all | whit | bandmix
    for tt in np.arange(0.0, 22.01, 0.5):
        todo = mat == 0
        if not todo.any():
            break
        qx = zx[todo] + ux[todo] * tt
        qy = zy[todo] + uy[todo] * tt
        qi = np.clip(np.rint(qx).astype(int), 0, w - 1)
        qj = np.clip(np.rint(qy).astype(int), 0, h - 1)
        dq = Dpix[qj, qi]
        beyond = dq >= need[todo]
        isink = L[qj, qi] < 110
        isbl = skip[qj, qi]
        st = stop_s[qj, qi]
        sk = skin[qj, qi] & beyond & ~isink & ~isbl & ~st
        ot = ((hair[qj, qi] | cloth[qj, qi] | bg[qj, qi]) & ~isink & ~isbl) | (dq > np.maximum(need[todo] + 3.0, 16.0)) | st
        idx = np.nonzero(todo)[0]
        hit = idx[sk]
        S[hit] = sub[qj[sk], qi[sk]]
        Sd[hit] = dq[sk]
        mat[hit] = 1
        oth = idx[ot & ~sk]
        mat[oth] = 2
    dom = mat == 1
    dom &= ~protect[y0:y1, x0:x1][zy, zx]
    if nodom is not None:
        dom &= ~nodom[y0:y1, x0:x1][zy, zx]
    if only is not None:
        dom &= only[y0:y1, x0:x1][zy, zx]
    # smooth S a little along the zone (median of the 3x3 neighbourhood of hits) to avoid normal streaks
    Smap = np.full((h, w, 3), np.nan)
    Smap[zy[dom], zx[dom]] = S[dom]
    Sm = Smap.copy()
    for c in range(3):
        ch = Smap[..., c]
        stack = [np.roll(np.roll(ch, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
        Sm[..., c] = np.nanmedian(np.stack(stack, 0), 0)
    S2 = Sm[zy, zx]
    S2 = np.where(np.isfinite(S2), S2, S)
    # supersampled band coverage beta (average of the subpixel ramps)
    beta = np.zeros(len(zy))
    inkf = np.zeros(len(zy))
    for a in range(ss):
        for b_ in range(ss):
            d = D4[zy * ss + a, zx * ss + b_]
            bwz, rz = bwe[zy, zx], Re[zy, zx]
            v = np.where(d <= 0, 0.0, np.clip((bwz + rz - d) / np.maximum(rz, 1e-3), 0, 1))
            v = np.where(rz < 1e-3, (d <= bwz).astype(float), v)
            beta += np.where(d > 0, v, 0.0)
            inkf += (d <= 0)
    nonink = ss * ss - inkf
    beta = np.where(nonink > 0, beta / np.maximum(nonink, 1), 0.0)
    inkf /= ss * ss
    P = sub[zy, zx]
    LP = P @ LUMA
    CP = P.max(1) - P.min(1)
    LS = S2 @ LUMA
    CS = S2.max(1) - S2.min(1)
    # residue beyond the band: old band material (band-like, whitish, a greyer lighter mix of band and skin)
    BGP = P[:, 2] - P[:, 1]
    BGS = S2[:, 2] - S2[:, 1]
    resid = (is_bandlike(P.astype(np.float32)) | ((LP > 200) & (CP < 46)) | (BGP > BGS + 6.0)) & (LP > LS - 10)
    newcol = beta[:, None] * B[None] + (1 - beta[:, None]) * S2
    out = P.copy()
    # ink inner AA pixels: replace the old band part of the mix with the new colour
    nbx = np.clip(np.rint(zx + ux * 1.6).astype(int), 0, w - 1)
    nby = np.clip(np.rint(zy + uy * 1.6).astype(int), 0, h - 1)
    N = sub[nby, nbx]
    LN = N @ LUMA
    LK = 16.0
    aa = dom & (dcur < 1.6) & (LP < LN - 12) & (LP < 175)
    alpha = np.clip((LN - LP) / np.maximum(LN - LK, 1e-3), 0, 1)
    bandpart = dom & ~aa & (beta > 1e-3)
    out[bandpart] = newcol[bandpart]
    # beyond the band and ramp: residue -> skin colour; clean skin kept
    beyond_b = dom & ~aa & (beta <= 1e-3)
    rr = beyond_b & resid
    out[rr] = S2[rr]
    # AA: P = a K + (1-a) N  ->  a K + (1-a) new(N)
    newN = (beta[:, None] * B[None] + (1 - beta[:, None]) * S2)
    o_aa = P[aa] + (1 - alpha[aa, None]) * (newN[aa] - N[aa])
    # an unmix that leaves the ink-to-new-colour range (over-saturated / out of gamut) falls back to a plain mix
    Kc = np.array([20.0, 11.0, 14.0])
    plain = alpha[aa, None] * Kc + (1 - alpha[aa, None]) * newN[aa]
    cmax = np.maximum(P[aa].max(1) - P[aa].min(1), newN[aa].max(1) - newN[aa].min(1)) + 8.0
    bad = ((o_aa.max(1) - o_aa.min(1)) > cmax) | (o_aa.min(1) < -2) | (o_aa.max(1) > 257)
    o_aa[bad] = plain[bad]
    out[aa] = o_aa
    # residue must be connected to the band: drop isolated residue fills (keep original there)
    rmask = np.zeros((h, w), bool)
    rmask[zy[rr], zx[rr]] = True
    core_m = np.zeros((h, w), bool)
    core_m[zy[bandpart | aa], zx[bandpart | aa]] = True
    core_m[zy[dom & (dcur <= 1.6)], zx[dom & (dcur <= 1.6)]] = True
    labr, nr = ndi.label(rmask | core_m, structure=np.ones((3, 3)))
    okr = np.zeros(nr + 1, bool)
    okr[np.unique(labr[core_m])] = True
    okr[0] = False
    iso = rmask & ~okr[labr]
    isoz = iso[zy, zx]
    out[isoz] = P[isoz]
    if keep is not None:
        kp = keep[y0:y1, x0:x1][zy, zx]
        out[kp] = P[kp]
    res = sub.copy()
    res[zy, zx] = out
    # crossfade with the original over `xfade` rows below the protected head rows
    if prot_row is not None and xfade > 0:
        ys = np.arange(y0, y1)
        wrow = np.clip((ys - prot_row) / float(xfade), 0, 1)[:, None, None]
        res = wrow * res + (1 - wrow) * sub
    res = np.clip(np.rint(res), 0, 255)
    full = img.copy().astype(np.float32)
    full[y0:y1, x0:x1] = res
    full[protect] = img[protect]
    change = (np.rint(full) != np.rint(img)).any(-1)
    info = dict(zone=int(zone.sum()), dom=int(dom.sum()), aa=int(aa.sum()), band=int(bandpart.sum()), resid=int(rr.sum()),
                changed=int(change.sum()))
    if debug:
        dbg = dict(zone=zone, D=Dpix, bw=bwe, O=O, skin=skin, hair=hair, cloth=cloth, roi=(x0, y0, x1, y1))
        dm = np.zeros((h, w), np.int8)
        dm[zy[dom], zx[dom]] = 1
        dm[zy[rr], zx[rr]] = 2
        dm[zy[aa], zx[aa]] = 3
        dbg["dom"] = dm
        info["dbg"] = dbg
    return full, change, info
