# balls.py: procedural glossy-black ball studs (vampire bites #3 #4, brow balls #2), cel style, rendered at 8x and
# box-downsampled. Works on any float RGB array whose pixel (0,0) sits at canon (ox, oy): the canon, a 1x rig plate,
# a mouth sprite. Light: key from front-above, a touch from image-left (his right) -> glint at about 10:30-11 o'clock.
import numpy as np
from scipy import ndimage as ndi
from render import S, grid, down, H2, Sphere, raymarch, contour_lines, smooth_step
from paintlib import luma, lineart, skin, skin_fill, inpaint, apply_shadow, over, blur8

LIGHT = np.array([-0.50, -0.60, 0.62]); LIGHT /= np.linalg.norm(LIGHT)   # ~40 deg left of vertical in the picture

BLACK = dict(outline=H2('#120707'), lit=H2('#4A3D42'), core=H2('#221717'), dark=H2('#0B0607'),
             spec=H2('#FFFFFF'), spec_edge=H2('#E9E4E8'), refl=H2('#6E4F54'))
BLACK_EAR = dict(BLACK, refl=H2('#6A5258'))
FACE_SHADOW = (0.80, 0.69, 0.69)      # contact shadow = local skin x this (warm, never grey)

def shade(N, P, c, r, pal, light=LIGHT, spec_th=0.962, rim=(25, 135), rk=1.0, rin=0.46, rout=0.76, th_lit=(0.60, 0.80), th_dk=(0.10, 0.32)):
    lam = N @ light
    a_lit = smooth_step(th_lit[0], th_lit[1], lam)
    a_dk = 1 - smooth_step(th_dk[0], th_dk[1], lam)
    col = pal['core'][None, None] * np.ones(lam.shape + (3,))
    col = col * (1 - a_lit[..., None]) + pal['lit'] * a_lit[..., None]
    col = col * (1 - a_dk[..., None]) + pal['dark'] * a_dk[..., None]
    dx = P[..., 0] - c[0]; dy = P[..., 1] - c[1]; rr = np.hypot(dx, dy) / r
    ang = np.degrees(np.arctan2(dy, dx)); a0, a1 = rim; amid = (a0 + a1) / 2; ah = (a1 - a0) / 2
    wang = 1 - smooth_step(0.55, 1.0, np.abs(ang - amid) / ah)
    wrad = smooth_step(rin, rin + 0.12, rr) * (1 - smooth_step(rout - 0.06, rout, rr))
    a_rf = (wang * wrad * rk)[..., None]
    col = col * (1 - a_rf) + pal['refl'] * a_rf
    H = light + np.array([0, 0, 1.0]); H /= np.linalg.norm(H)
    nh = N @ H
    a_edge = smooth_step(spec_th - 0.012, spec_th, nh)[..., None]
    a_core = smooth_step(spec_th + 0.008, spec_th + 0.02, nh)[..., None]
    col = col * (1 - a_edge) + pal['spec_edge'] * a_edge
    col = col * (1 - a_core) + pal['spec'] * a_core
    return col

def stud(img, c, d, old_c=None, old_r=None, pal=BLACK, shadow=FACE_SHADOW, protect_fn=None, origin=(0, 0),
         contact=dict(dx=0.7, dy=1.0, grow=0.5, blur=0.45, k=1.0), seat=dict(k=0.75, ang=70, half=75),
         fill='skin', outline_w=1.0, **shade_kw):
    """Paint one glossy black ball stud into img (float RGB, modified in place).
    c, old_c: canon coords of the new / old ball centre; d: new diameter (px at 1x); old_r: radius of the old ball
    (its pale halo is erased too). origin: canon coords of img[0,0]. Returns the changed box in img coords."""
    ox, oy = origin
    c = (c[0] - ox, c[1] - oy); old_c = c if old_c is None else (old_c[0] - ox, old_c[1] - oy)
    old_r = d / 2 - 0.3 if old_r is None else old_r
    m = int(np.ceil(d / 2 + 4))
    x0, y0 = int(np.floor(c[0])) - m, int(np.floor(c[1])) - m; x1, y1 = x0 + 2 * m + 1, y0 + 2 * m + 1
    x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, img.shape[1]), min(y1, img.shape[0])
    if (x0c, y0c, x1c, y1c) != (x0, y0, x1, y1):
        raise ValueError('stud box leaves the image: %s' % ((x0, y0, x1, y1),))
    box = (x0, y0, x1, y1)
    sub0 = img[y0:y1, x0:x1].copy()
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
    # 1. erase the old ball and its pale halo (line art protected), refill from the skin around it
    er = np.hypot(xx - old_c[0], yy - old_c[1]) <= old_r + 1.7
    prot = lineart(sub0) if protect_fn is None else protect_fn(sub0, xx + ox, yy + oy)
    er &= ~prot
    Ls = luma(sub0); sk = skin(sub0) & ~er
    med = np.median(Ls[sk]) if sk.sum() > 8 else np.median(Ls[~er])
    ok = skin(sub0) & (np.abs(Ls - med) < 14) & ~prot
    if fill == 'skin' and ok.sum() > 12: skin_fill(img, box, er, fit_ring=(1, 4), ok=ok)
    else: inpaint(img, box, er)
    # 2. render the ball at 8x
    X, Y = grid(box); r = d / 2
    hit, P, N, idx = raymarch([Sphere((c[0], c[1], 0.0), r)], X, Y, zmax=20, iters=90)
    col = shade(N, P, c, r, pal, **shade_kw)
    col[contour_lines(hit, P[..., 2], outline_w, depth_jump=0.8, ids=idx)] = pal['outline']
    # 3. contact shadow (soft, lower-right) + seat (thin darker crescent at the base)
    cs = np.hypot(X - c[0] - contact['dx'], Y - c[1] - contact['dy']) < r + contact['grow']
    a_cs = np.clip(blur8(cs, contact['blur']) * contact['k'], 0, 1)
    rr = np.hypot(X - c[0], Y - c[1]); ang = np.degrees(np.arctan2(Y - c[1], X - c[0]))
    seat8 = (rr > r - 0.2) & (rr < r + 0.55) & (np.abs(((ang - seat['ang'] + 180) % 360) - 180) < seat['half'])
    a_seat = blur8(seat8, 0.25) * seat['k']
    where = skin(sub0) & ~prot
    apply_shadow(img, box, down(a_cs), shadow, where)
    apply_shadow(img, box, down(a_seat), shadow, where)
    # 4. the ball over everything
    over(img, box, col, hit.astype(float))
    return box

def lip_protect(sub, xx, yy):
    """the lower lip's vermilion and line art are never painted over (vampire bites)"""
    return lineart(sub) | ((sub[..., 0] - sub[..., 2]) > 56)

def brow_protect_for(y_brow0, y_brow1):
    """the brow line between the two brow balls (canon y range) is never painted over"""
    return lambda sub, xx, yy: lineart(sub) | ((luma(sub) < 140) & (yy > y_brow0) & (yy < y_brow1))

def ball_metrics(img, c, d, origin=(0, 0)):
    """PIERCING_STYLE section 5 checks for one black ball (luma, 1x)."""
    L = luma(img); cx, cy = c[0] - origin[0], c[1] - origin[1]
    x0, y0 = int(cx) - 12, int(cy) - 12; sub = L[y0:y0 + 25, x0:x0 + 25]
    yy, xx = np.mgrid[y0:y0 + 25, x0:x0 + 25] + 0.5; X = xx - cx; Y = yy - cy; rad = np.hypot(X, Y); R = d / 2
    ins = rad <= R - 0.5; ul = (X + Y) < 0; lr = (X + Y) > 0
    ring = (rad > R + 0.5) & (rad < R + 2.2); far = (rad > R + 4) & (rad < R + 7)
    # ring and skin samples ignore line art (a brow line or lip line touching the ring is not a shadow or a halo)
    rgb = img[y0:y0 + 25, x0:x0 + 25]
    la = lineart(rgb) | (luma(rgb) < 60) | ((rgb[..., 0] - rgb[..., 2]) > 56)    # line art, near-black, lip vermilion
    ring &= ~la; far &= ~la
    imax = np.argmax(np.where(ins, sub, -1)); my, mx = np.unravel_index(imax, sub.shape)
    ang = (np.degrees(np.arctan2(X[my, mx], -Y[my, mx])) % 360)      # 0 = 12 o'clock, clockwise
    clock = ((ang / 30) % 12) or 12
    sk = np.median(sub[far])
    # diameter: half-coverage of darkness against the local skin
    dark = np.clip((sk - sub) / max(sk - 30, 1), 0, 1); dia = 2 * np.sqrt(dark[rad < R + 2.5].sum() / np.pi)
    return dict(max=int(round(sub[ins].max())), glint_clock=round(float(clock), 1),
                max_in_UL=bool(X[my, mx] < 0.3 and Y[my, mx] < 0.3),
                ul_minus_lr=round(float(sub[ins & ul].mean() - sub[ins & lr].mean()), 1),
                halo=round(float(sub[ring & ul].mean() - sk), 1),
                contact=round(float(sub[ring & lr].mean() - sub[ring & ul].mean()), 1),
                contact_vs_skin=round(float(sub[ring & lr].mean() - sk), 1),
                diam=round(float(dia), 2))
