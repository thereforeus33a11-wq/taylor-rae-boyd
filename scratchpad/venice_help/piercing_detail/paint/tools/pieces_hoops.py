# pieces_hoops.py: chrome rings (ear hoops, septum) as 3D tori, cel chrome bands, entry darkening, contact shadows.
import numpy as np
from scipy import ndimage as ndi
from render import S, grid, down, H2, Torus, Sphere, Capsule, rot, raymarch, contour_lines, shade_chrome, shade_tube, torus_tangent, capsule_tangent, smooth_step, LP, L3
from common import luma, lineart, skin, inpaint, nc_fill, apply_shadow, over, disk, blur8, shift8, up_mask

DARK_CHROME = dict(outline=H2('#140C0D'), core=H2('#2A2225'), shadow=H2('#5F575C'), lit=H2('#9C959B'),
                   stripe=H2('#F2F0F3'), refl=H2('#7E686B'), bands=(0.47, 0.13, -0.24, -0.46), abands=(17, -27, -52, -63))
BRIGHT_SILVER = dict(outline=H2('#1A1012'), core=H2('#3E373C'), shadow=H2('#8C868C'), lit=H2('#C8C3C8'),
                     stripe=H2('#FAF9FB'), refl=H2('#A68E91'), bands=(0.47, 0.13, -0.24, -0.46), abands=(20, -24, -42, -54))
ANG_LIGHT = np.degrees(np.arctan2(LP[1], LP[0]))          # about -123 deg (10-11 o'clock)

def angdiff(a, b): return (a - b + 180) % 360 - 180

def default_gain(phi, dash_at=60, dash_w=13, low=0.0):
    """stripe gain by screen angle around the ring centre: full on the upper-left, fading, one dash at ~5 o'clock"""
    c = np.cos(np.radians(angdiff(phi, ANG_LIGHT)))
    g = np.maximum(smooth_step(-0.55, 0.15, c), low)
    if dash_at is not None:
        g = np.maximum(g, 0.85 * (np.abs(angdiff(phi, dash_at)) < dash_w))
    return g

def hoop(out, changed, box, prims, pal, target1x, occl1x=None, gain_fn=default_gain, centre=None,
         inner_k=0.55, entry_px=5.0, shadow_factor=(0.8, 0.73, 0.72), shadow_off=(0.5, 1.0), shadow_k=0.85,
         protect1x=None, erase_extra1x=None, outline_w=1.0, entry_shadow_k=0.8, post_fn=None, depth_jump=None, clip1x=None, src_ok1x=None):
    """paint one ring. target1x: canon mask of the old piece (local to box). occl1x: 1x mask of what hides the ring."""
    x0, y0, x1, y1 = box
    sub0 = out[y0:y1, x0:x1].copy()
    X, Y = grid(box)
    if isinstance(prims, dict):                         # precomputed 2D stroke layer
        L_ = prims
        hit = L_['vis']; P = np.stack([X, Y, L_['depth']], -1); N = L_['N']; idx = np.zeros(hit.shape, int)
    else:
        hit, P, N, idx = raymarch(prims, X, Y, zmax=30, iters=140)
    occl8 = up_mask(occl1x) if occl1x is not None else np.zeros(hit.shape, bool)
    vis = hit & ~occl8
    if clip1x is not None:
        clip8 = up_mask(ndi.binary_dilation(clip1x, iterations=0) if False else clip1x)
        vis &= clip8
        miss = clip8 & ~vis & ~occl8
    else: miss = None
    # --- shading
    tor = prims[0] if not isinstance(prims, dict) else None
    c = (tor.c if centre is None else np.array(centre)) if tor is not None else np.array(centre)
    phi = np.degrees(np.arctan2(Y - c[1], X - c[0]))
    g = gain_fn(phi)
    inner = np.zeros(hit.shape)
    if tor is not None and hasattr(tor, 'radial_dot'):
        inner = np.clip(-tor.radial_dot(P, N), 0, 1) * inner_k / 0.55
    T = np.zeros_like(N)
    for k, pr in enumerate(prims if not isinstance(prims, dict) else []):
        sel = idx == k
        if isinstance(pr, Torus): T[sel] = torus_tangent(pr, P[sel])
        elif isinstance(pr, Capsule): T[sel] = capsule_tangent(pr, P[sel])
        else: T[sel] = np.array([1.0, 0, 0])
    if isinstance(prims, dict): col = prims['col']
    else: col, alpha = shade_tube(N, T, pal, gain=g, inner=inner)
    # entry darkening: the tube goes to its core tone over ~one tube width before it enters the skin
    hidden = hit & ndi.binary_erosion(occl8, iterations=int(1.2 * S))   # where the tube really goes into the skin (not edge slivers)
    if occl1x is not None and hidden.any():
        d_occ = ndi.distance_transform_edt(~hidden) / S
        e = (1 - smooth_step(0.0, entry_px, d_occ)) * vis
        col = col * (1 - 0.85 * e[..., None]) + pal['core'] * 0.85 * e[..., None]
    if post_fn is not None: col = post_fn(col, vis, P, N, idx, X, Y)
    dj = ((tor.r * 0.9) if tor is not None else 1.5) if depth_jump is None else depth_jump
    if isinstance(prims, dict) and 'zbase' in prims:       # strokes: depth edges from the smooth base depth only
        line = contour_lines(vis, np.where(vis, prims['zbase'], -1e9), outline_w, depth_jump=0.9)
    else:
        line = contour_lines(vis, np.where(vis, P[..., 2], -1e9), outline_w, depth_jump=dj)
    col[line] = pal['outline']
    if miss is not None:
        col[miss] = pal.get('miss', pal['outline']); vis = vis | miss
    a8 = vis.astype(float)
    # --- erase the old piece + its pale halo (never the line art or protected pixels), then shadows, then the ring
    vis1 = down(a8) > 0.02
    er = ndi.binary_dilation(target1x | vis1, disk(2.0))
    if erase_extra1x is not None: er |= erase_extra1x
    prot = lineart(sub0) | ((luma(sub0) < 90) & ~ndi.binary_dilation(target1x, iterations=1))   # any dark line that is not the piece
    if protect1x is not None: prot |= protect1x
    if occl1x is not None: prot |= occl1x & ~ndi.binary_dilation(target1x, disk(1.0))   # skin that hides the ring stays
    er &= ~prot
    if erase_extra1x is not None: er |= erase_extra1x & ~vis1      # targeted: stale canon outline the new ring no longer covers
    if src_ok1x is None:
        Ls = luma(sub0); rb = sub0[..., 0] - sub0[..., 2]
        src_ok1x = ~prot & ~ndi.binary_dilation(target1x, iterations=3)
    nc_fill(out, box, er, src_ok1x)
    where = skin(sub0) & ~(protect1x if protect1x is not None else np.zeros_like(er))
    sh = blur8(shift8(vis, *shadow_off) > 0.5, 0.5) * shadow_k
    apply_shadow(out, box, down(sh) * (1 - down(a8)), shadow_factor, where)
    if occl1x is not None and hidden.any():                # 1-px skin shadow arc beside the hole
        near_h = ndi.distance_transform_edt(~hidden) / S < 2.5
        ring_e = ndi.binary_dilation(vis, iterations=int(1.2 * S)) & occl8 & near_h
        sh2 = blur8(shift8(ring_e, 0.3, 0.6) > 0.5, 0.35) * entry_shadow_k
        apply_shadow(out, box, down(sh2), shadow_factor, where)
    over(out, box, col, a8)
    changed[y0:y1, x0:x1] |= np.abs(out[y0:y1, x0:x1] - sub0).max(-1) > 0.5
    return dict(vis=vis, col=col)
