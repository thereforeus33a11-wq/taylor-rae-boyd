# skull.py: the navel barbell (2 silver balls, bar) and a sculpted silver skull from a height field.
import numpy as np, cv2
from scipy import ndimage as ndi
from render import S, grid, down, H2, Sphere, Capsule, raymarch, contour_lines, shade_black, shade_tube, capsule_tangent, smooth_step, L3, HV
from common import luma, lineart, skin, inpaint, nc_fill, apply_shadow, over, disk, blur8, shift8, up_mask
from skull_masks import skull_masks, NAVBOX
from pieces_balls import SILVER_BALL
from pieces_hoops import BRIGHT_SILVER

BELLY = (0.842, 0.79, 0.78)
SK = dict(outline=H2('#1A1012'), hi=H2('#FFFFFF'), lit=H2('#E4E0E5'), body=H2('#C8C3C8'), shadow=H2('#8C868C'),
          dark=H2('#5A5459'), refl=H2('#A68E91'), sock=H2('#120C0E'), sock_dk=H2('#070405'), sock_rim=H2('#57505A'))

def up8(m1x, sigma=0.0):
    f = cv2.resize(m1x.astype(np.float32), (m1x.shape[1] * S, m1x.shape[0] * S), interpolation=cv2.INTER_LINEAR)
    if sigma > 0: f = ndi.gaussian_filter(f, sigma * S)
    return f

def skull_layer(canon, box):
    d = skull_masks(canon.astype(np.uint8))
    x0, y0, x1, y1 = box
    assert box == NAVBOX
    X, Y = grid(box)
    sil = up8(d['sil'], 0.35) > 0.5
    lab = d['lab']; F = d['feats']
    # sockets = the two big dark blobs, nose = the small one on the midline
    big = sorted(F, key=lambda k: -F[k][2])[:2]
    sock1 = np.isin(lab, big)
    nose_k = min((k for k in F if 8 <= F[k][2] <= 30 and abs(F[k][0] - 837.7) < 2.5), key=lambda k: abs(F[k][1] - 989.5))
    nose1 = lab == nose_k
    sock = up8(ndi.binary_dilation(sock1, iterations=0) if False else sock1, 0.3) > 0.5
    nose = up8(nose1, 0.25) > 0.5
    # teeth gaps (measured on the canon): 3 vertical grooves; jaw zone below the cheekbones
    gaps = np.zeros(X.shape, bool)
    for gx in (833.5, 838.5, 843.0):
        gaps |= (np.abs(X - gx) < 0.55) & (Y > 994.2) & (Y < 1002.5)
    # ---- height field (px units)
    dist = ndi.distance_transform_edt(sil) / S
    bev = 2.4
    h = np.sqrt(np.clip(1 - (1 - np.clip(dist / bev, 0, 1)) ** 2, 0, 1)) * bev * 0.9
    crx, cry, ax, ay = 838.0, 980.5, 17.5, 16.5
    dome = np.sqrt(np.clip(1 - ((X - crx) / ax) ** 2 - ((Y - cry) / ay) ** 2, 0, 1))
    jawz = smooth_step(990.5, 994.5, Y)                               # jaw/teeth: a lower, flatter front plane
    h += 5.0 * dome * (1 - 0.65 * jawz)
    # brow ridge above each socket, cheekbones under the outer lower socket edge
    for sx in (829.9, 845.1):
        h += 0.9 * np.exp(-(((X - sx) / 4.2) ** 2 + ((Y - 976.6) / 1.5) ** 2))
    for cx_, cy_ in ((825.6, 989.2), (850.2, 989.0)):
        h += 1.0 * np.exp(-(((X - cx_) / 2.2) ** 2 + ((Y - cy_) / 1.6) ** 2))
    h -= 1.2 * np.exp(-(((Y - 992.6) / 0.9) ** 2)) * (np.abs(X - 838) < 11) * (1 - smooth_step(5, 9, np.abs(X - 838)) * 0.0)
    sockf = ndi.gaussian_filter(sock.astype(float), 0.55 * S)
    h -= 4.0 * sockf
    h -= 2.6 * ndi.gaussian_filter(nose.astype(float), 0.4 * S)
    h -= 1.6 * ndi.gaussian_filter(gaps.astype(float), 0.3 * S)
    h = ndi.gaussian_filter(h, 0.22 * S)
    gy, gx = np.gradient(h, 1.0 / S)
    N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    lam = N @ L3; nh = N @ HV
    # ---- cel tones
    col = np.empty(h.shape + (3,)); col[:] = SK['dark']
    def lay(c, a):
        nonlocal col; col = col * (1 - a[..., None]) + np.asarray(c) * a[..., None]
    lay(SK['shadow'], smooth_step(0.30, 0.40, lam))
    lay(SK['body'], smooth_step(0.56, 0.66, lam))
    lay(SK['lit'], smooth_step(0.86, 0.92, lam))
    # reflected warm line inside the lower-right edge
    rim = (dist > 0.9) & (dist < 2.0) & ((N[..., 0] * 0.45 + N[..., 1] * 0.89) > 0.35)
    lay(SK['refl'], ndi.gaussian_filter(rim.astype(float), 0.25 * S) * 0.9)
    # crisp crescent highlight on the upper-left of the dome (oval minus a shifted oval)
    o1 = (((X - 830.0) / 6.2) ** 2 + ((Y - 970.6) / 3.1) ** 2) < 1
    o2 = (((X - 831.6) / 6.0) ** 2 + ((Y - 972.4) / 3.0) ** 2) < 1
    rot_ = np.radians(-28)
    def oval(cx_, cy_, a, b):
        u = (X - cx_) * np.cos(rot_) + (Y - cy_) * np.sin(rot_); v = -(X - cx_) * np.sin(rot_) + (Y - cy_) * np.cos(rot_)
        return (u / a) ** 2 + (v / b) ** 2 < 1
    cres = oval(830.4, 971.6, 6.0, 2.6) & ~oval(831.6, 973.2, 6.2, 2.5) & (dist > 1.3)
    lay(SK['hi'], ndi.gaussian_filter(cres.astype(float), 0.12 * S))
    # small hard glints: tops of the cheekbones and the teeth (1-px highlight at each tooth's top-left)
    gl = (nh > 0.975) & (sockf < 0.1) & (dist > 1.2) & ~((Y < 978) & (dome > 0.3))
    lay(SK['hi'], gl.astype(float) * 0.9)
    for tx0, tx1 in ((829.2, 833.0), (834.0, 838.0), (839.0, 842.5), (843.5, 847.2)):
        t = (X > tx0 + 0.3) & (X < tx0 + 1.6) & (Y > 994.4) & (Y < 995.6)
        lay(SK['hi'], t.astype(float) * 0.85)
        b = (X > tx0) & (X < tx1) & (Y > 1000.6) & (Y < 1001.8)
        lay(SK['shadow'], b.astype(float) * 0.7)
    # sockets / nose / gaps: near-black, upper rim darkest, lower-inner rim catches light
    hole = np.clip(np.maximum(ndi.gaussian_filter(sock.astype(float), 0.18 * S), ndi.gaussian_filter(nose.astype(float), 0.15 * S)), 0, 1)
    hc = np.empty_like(col); hc[:] = SK['sock']
    sk_lit = smooth_step(0.70, 0.86, lam) * hole
    sk_dk = (1 - smooth_step(0.15, 0.4, lam)) * hole
    hc = hc * (1 - sk_dk[..., None]) + SK['sock_dk'] * sk_dk[..., None]
    hc = hc * (1 - sk_lit[..., None]) + SK['sock_rim'] * sk_lit[..., None]
    col = col * (1 - hole[..., None]) + hc * hole[..., None]
    gapf = ndi.gaussian_filter(gaps.astype(float), 0.15 * S)
    lay(SK['sock'], np.clip(gapf * 1.6, 0, 1) * (Y < 1002.0))
    # outline
    line = sil & (dist <= 1.0)
    col[line] = SK['outline']
    return col, sil, h

def navel(out, changed, canon):
    box = NAVBOX; x0, y0, x1, y1 = box
    sub0 = out[y0:y1, x0:x1].copy()
    X, Y = grid(box)
    # --- bar + balls (SDF), behind the skull
    bl, br = (810.0, 984.2), (869.0, 985.7)
    bar = Capsule((812.0, 985.9, -1.0), (867.0, 986.8, -1.0), 1.55)
    balls = [Sphere((bl[0], bl[1], 0.0), 6.25), Sphere((br[0], br[1], 0.0), 6.25)]
    prims = balls + [bar]
    hit, P, N, idx = raymarch(prims, X, Y, zmax=30, iters=140)
    col = np.zeros(X.shape + (3,))
    for k, c in enumerate((bl, br)):
        p = dict(SILVER_BALL); p['spec_th'] = 0.962; p['rk'] = 0.9; p['rin'] = 0.55; p['rout'] = 0.80
        cb = shade_black(N, P, c, 6.25, p, rim_side=(25, 135))
        sel = idx == k; col[sel] = cb[sel]
    T = np.zeros_like(N); T[idx == 2] = capsule_tangent(bar, P[idx == 2])
    pb = dict(BRIGHT_SILVER); pb['abands'] = (16, -25, -52, -64)
    cbar, _ = shade_tube(N, T, pb)
    sel = idx == 2
    # 1-px dark occlusion where the bar meets each ball
    near_ball = np.minimum(np.hypot(X - bl[0], Y - bl[1]) - 6.25, np.hypot(X - br[0], Y - br[1]) - 6.25)
    occ = 1 - smooth_step(0.0, 1.2, near_ball)
    cbar = cbar * (1 - 0.7 * occ[..., None]) + SK['outline'] * 0.7 * occ[..., None]
    col[sel] = cbar[sel]
    line = contour_lines(hit, np.where(hit, P[..., 2], -1e9), 1.0, depth_jump=0.6, ids=idx)
    line_bar = contour_lines(hit, np.where(hit, P[..., 2], -1e9), 0.7, depth_jump=0.6, ids=idx)
    col[np.where(idx == 2, line_bar, line) & hit] = SILVER_BALL['outline']
    a_bb = hit.astype(float)
    # --- skull: keep the canon skull pixels, paint sculpting cues over them (see skull_paintover)
    dm = skull_masks(canon.astype(np.uint8)); ssil1 = dm['sil']
    ssil = up8(ssil1, 0.3) > 0.5
    occ2 = ndi.distance_transform_edt(~ssil) / S
    sh_bar = (1 - smooth_step(0.0, 1.2, occ2)) * hit * (idx == 2)        # bar darkens where it meets the skull
    col = col * (1 - 0.75 * sh_bar[..., None]) + SK['outline'] * 0.75 * sh_bar[..., None]
    a_bb = a_bb * (~ssil)
    a8 = a_bb
    # --- erase old halo (2 px around the old metal), keep the canon's own soft shadow under the skull
    dm = skull_masks(canon.astype(np.uint8))
    vis1 = (down(a8) > 0.02) | ssil1
    er = ndi.binary_dilation(vis1, disk(1.8)) & ~vis1
    er &= ~lineart(sub0)
    Ls = luma(sub0)
    er &= Ls > np.percentile(Ls[skin(sub0) & ~vis1], 35)          # only the pale halo, not the existing shadow
    src = skin(sub0) & ~ndi.binary_dilation(vis1, disk(2.6))
    nc_fill(out, box, er, src)
    # --- cast shadow: skull + bar float a little in front, so a soft shadow falls below and a touch right
    where = skin(sub0)
    sh = blur8(shift8(a8 > 0.5, 0.8, 1.6) > 0.5, 0.7) * 0.75
    apply_shadow(out, box, down(sh) * (1 - down(a8)) * ~ssil1, BELLY, where)
    # seat + contact under each ball (lower-right)
    for c in (bl, br):
        rr = np.hypot(X - c[0], Y - c[1]); ang = np.degrees(np.arctan2(Y - c[1], X - c[0]))
        seat = (rr > 6.0) & (rr < 6.8) & (np.abs(((ang - 65 + 180) % 360) - 180) < 70)
        apply_shadow(out, box, down(blur8(seat, 0.3)) * 0.8, BELLY, where)
    over(out, box, col, a8)
    skull_paintover(out, canon, box, ssil1)
    changed[y0:y1, x0:x1] |= np.abs(out[y0:y1, x0:x1] - sub0).max(-1) > 0.5
    return box

def skull_paintover(out, canon, box, ssil1x):
    """sculpting cues painted over the canon's own skull pixels (paint layers + multiply layers, 8x -> 1x)."""
    d = skull_masks(canon.astype(np.uint8)); lab = d['lab']; F = d['feats']
    x0, y0, x1, y1 = box
    X, Y = grid(box)
    sil = up8(ssil1x, 0.3) > 0.5
    dist = ndi.distance_transform_edt(sil) / S
    big = sorted(F, key=lambda k: -F[k][2])[:2]
    paints = []; mults = []
    def P_(col, a): paints.append((np.asarray(col, float), np.clip(a, 0, 1)))
    def M_(f, a): mults.append((np.asarray(f, float), np.clip(a, 0, 1)))
    ccx, ccy = 838.0, 980.0
    ang = np.degrees(np.arctan2(Y - ccy, X - ccx))
    # cranium: shadow body toward the lower-right edge, warm reflected line inside it, crisp crescent highlight up-left
    wr = (1 - smooth_step(25, 75, np.abs(((ang - 20 + 180) % 360) - 180))) * (Y < 993)
    M_((0.80, 0.80, 0.82), wr * smooth_step(1.0, 1.4, dist) * (1 - smooth_step(3.0, 4.6, dist)) * 0.9)
    rf = (1 - smooth_step(20, 45, np.abs(((ang - 40 + 180) % 360) - 180))) * (Y < 994)
    P_(SK['refl'], rf * smooth_step(0.95, 1.15, dist) * (1 - smooth_step(1.65, 1.9, dist)) * 0.75)
    cr = (1 - smooth_step(14, 34, np.abs(((ang + 118 + 180) % 360) - 180)))
    P_(SK['hi'], cr * smooth_step(1.55, 1.75, dist) * (1 - smooth_step(2.75, 2.95, dist)))
    # sockets: deep, upper rim darkest, lower-inner rim catching light; brow overhang shadow just above
    for k in big:
        m1 = lab == k
        m8 = up8(m1, 0.2) > 0.5
        cx, cy, _ = F[k]
        ys, xs = np.nonzero(m1); top = ys.min() + y0; bot = ys.max() + y0 + 1
        dd = ndi.distance_transform_edt(m8) / S
        t = np.clip((Y - top) / max(bot - top, 1), 0, 1)
        col = SK['sock_dk'][None, None] * (1 - t[..., None]) + SK['sock'] * t[..., None]
        inner_dir = np.array([838.0 - cx, 6.0]); inner_dir /= np.linalg.norm(inner_dir)
        side = ((X - cx) * inner_dir[0] + (Y - cy) * inner_dir[1]) / 4.5
        rim = smooth_step(0.35, 0.75, side) * smooth_step(0.15, 0.35, dd) * (1 - smooth_step(0.9, 1.25, dd))
        col = col * (1 - rim[..., None]) + SK['sock_rim'] * rim[..., None]
        P_(np.zeros(3), 0 * dd)   # placeholder keeps order simple
        paints[-1] = (col, m8.astype(float))
        # brow overhang: darker band on the skull just above the socket
        dout = ndi.distance_transform_edt(~m8) / S
        above = (Y < cy - 1.0) & (dout > 0) & (dout < 1.6)
        M_((0.72, 0.72, 0.75), above * (1 - smooth_step(0.9, 1.6, dout)) * (dist > 1.1))
        # cheekbone: lit bump under the outer-lower edge, short shadow beneath it
        sgn = -1 if cx < 838 else 1
        bx, by = cx + sgn * 3.6, cy + 5.4
        hb = (((X - bx) / 1.7) ** 2 + ((Y - by) / 0.8) ** 2) < 1
        P_(SK['lit'], ndi.gaussian_filter(hb.astype(float), 0.15 * S) * 0.9 * (dist > 1.1))
        sb = (((X - bx - 0.4) / 2.0) ** 2 + ((Y - by - 1.3) / 0.7) ** 2) < 1
        M_((0.74, 0.74, 0.77), ndi.gaussian_filter(sb.astype(float), 0.15 * S) * (dist > 1.1))
    # nose: light 1-px edge on its lower side
    nose_k = min((k for k in F if 8 <= F[k][2] <= 30 and abs(F[k][0] - 837.7) < 2.5), key=lambda k: abs(F[k][1] - 989.5))
    n8 = up8(lab == nose_k, 0.15) > 0.5
    dn = ndi.distance_transform_edt(~n8) / S
    P_(SK['shadow'], (dn > 0) & (dn < 0.9) & (Y > F[nose_k][1] + 0.6))
    # teeth: highlight on each tooth's top-left, darker bottom edge
    for tx0, tx1 in ((829.4, 833.0), (834.0, 838.0), (839.0, 842.5), (843.5, 847.0)):
        th = (X > tx0 + 0.2) & (X < tx0 + 1.4) & (Y > 994.6) & (Y < 996.4)
        P_(SK['hi'], th * 0.9 * sil)
        bt = (X > tx0) & (X < tx1) & (Y > 1000.4) & (Y < 1001.6)
        M_((0.70, 0.70, 0.73), bt * sil)
    # apply at 1x: multiplies first, then paints
    sub = out[y0:y1, x0:x1]
    for f, a in mults:
        a1 = down(a)[..., None]; sub[:] = sub * (1 - a1) + sub * f * a1
    for c, a in paints:
        a1 = down(a); cc = down(np.broadcast_to(c, a.shape + (3,)) * a[..., None])
        sub[:] = sub * (1 - a1[..., None]) + cc
