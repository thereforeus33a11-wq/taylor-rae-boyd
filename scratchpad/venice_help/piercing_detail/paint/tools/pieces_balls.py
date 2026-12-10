# pieces_balls.py: black-gloss studs (vampire bites, brow balls, helix ball) and the silver ball recipe.
import numpy as np
from scipy import ndimage as ndi
from render import S, grid, down, H2, Sphere, Capsule, raymarch, contour_lines, shade_black, smooth_step, L3
from common import luma, lineart, skin, skin_fill, inpaint, apply_shadow, over, disk, blur8, shift8

BLACK = dict(outline=H2('#120707'), lit=H2('#4A3D42'), core=H2('#221717'), dark=H2('#0B0607'),
             spec=H2('#FFFFFF'), spec_edge=H2('#E9E4E8'), refl=H2('#6E4F54'))
SILVER_BALL = dict(th_lit=(0.84, 0.92), th_dk=(0.50, 0.62), outline=H2('#1A1012'), lit=H2('#DCD8DD'), core=H2('#8C868C'), dark=H2('#3E373C'),
                   spec=H2('#FFFFFF'), spec_edge=H2('#F6F4F7'), refl=H2('#A68E91'))

def ball_layer(box, c, d, pal, extra=(), outline_w=1.0, spec_th=0.955, rim=(25, 135), rk=0.9, rin=0.50, rout=0.74):
    """render a sphere (plus optional extra primitives, e.g. a post) at 8x. Returns rgb8, a8, vis8, P, N"""
    X, Y = grid(box); r = d / 2
    prims = [Sphere((c[0], c[1], 0.0), r)] + list(extra)
    hit, P, N, idx = raymarch(prims, X, Y, zmax=20, iters=90)
    p = dict(pal); p['spec_th'] = spec_th; p['rk'] = rk; p['rin'] = rin; p['rout'] = rout
    col = shade_black(N, P, c, r, p, rim_side=rim)
    line = contour_lines(hit, P[..., 2], outline_w, depth_jump=0.8, ids=idx)
    col[line] = pal['outline']
    return col, hit.astype(float), hit, P, N, idx

def stud(out, changed, c, d, pal, old_c, old_r, shadow_factor, extra=(), protect_fn=None, shade_extra=None,
         contact=dict(dx=0.55, dy=0.95, grow=0.35, blur=0.45, k=0.95), seat=dict(k=0.6, ang=70, half=75), fill='skin', where_extra=None, **kw):
    """one stud: erase the old ball + its pale halo, lay a warm contact shadow + seat, paint the new ball."""
    m = int(np.ceil(d / 2 + 4))
    box = (int(np.floor(c[0])) - m, int(np.floor(c[1])) - m, int(np.floor(c[0])) + m + 1, int(np.floor(c[1])) + m + 1)
    x0, y0, x1, y1 = box
    sub0 = out[y0:y1, x0:x1].copy()
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
    # 1. erase old ball + halo
    er = np.hypot(xx - old_c[0], yy - old_c[1]) <= old_r + 1.7
    prot = lineart(sub0) if protect_fn is None else protect_fn(sub0, xx, yy)
    er &= ~prot
    Ls = luma(sub0); med = np.median(Ls[skin(sub0) & ~er])
    ok = skin(sub0) & (np.abs(Ls - med) < 14) & ~prot
    if fill == 'skin': skin_fill(out, box, er, fit_ring=(1, 4), ok=ok)
    else: inpaint(out, box, er)
    # 2. render
    col, a8, vis, P, N, idx = ball_layer(box, c, d, pal, extra=extra, **kw)
    if shade_extra is not None: col = shade_extra(col, vis, P, N, idx)
    # 3. contact shadow (soft, lower-right) + seat (thin darker crescent at the base, lower half)
    X, Y = grid(box); r = d / 2
    cs = np.hypot(X - c[0] - contact['dx'], Y - c[1] - contact['dy']) < r + contact['grow']
    a_cs = np.clip(blur8(cs, contact['blur']) * contact['k'], 0, 1)
    rr = np.hypot(X - c[0], Y - c[1]); ang = np.degrees(np.arctan2(Y - c[1], X - c[0]))
    seat8 = (rr > r - 0.2) & (rr < r + 0.55) & (np.abs(((ang - seat.get('ang', 70) + 180) % 360) - 180) < seat.get('half', 75))
    a_seat = blur8(seat8, 0.25) * seat['k']
    sub = out[y0:y1, x0:x1]
    where = skin(sub0) & ~prot
    if where_extra is not None: where &= where_extra(xx, yy)
    apply_shadow(out, box, down(a_cs), shadow_factor, where)
    apply_shadow(out, box, down(a_seat), shadow_factor, where)
    # 4. ball over
    over(out, box, col, a8)
    changed[y0:y1, x0:x1] |= np.abs(out[y0:y1, x0:x1] - sub0).max(-1) > 0.5
    return box
