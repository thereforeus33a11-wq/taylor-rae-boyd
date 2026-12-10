#!/usr/bin/env python3
"""chest_front.py - make the soft-chest swell readable from the FRONT on his black tee (v3).

usage: python3 chest_front.py IN.png OUT.png [--strength cel|subtle|clear] [--debug DIR]

v3b (review fix, default "cel"): the v3a "clear" pass read as one soft haze behind the print, with no shape and
nothing visible at thumbnail size. "cel" draws each pec as its own cel light shape (soft top, a defined lower
edge parallel to the pec border, plain fabric between them at the breastbone), a defined turn-under shadow
under each pec that is thin toward the breastbone and widest toward the armpits (y ~730-776 at the sides, the
cue that reads at thumbnail), and one faint drape fold per side from the lower pec toward the hem. The middle
stays flat: no cleavage line, no under-curve at the centre, no nipple marks. The old "subtle"/"clear" passes are
kept unchanged for reference.

Flat male chest with a touch of softness (HIM_DETAILS "Chest", DECISIONS AU): two wide, low pec PLATES whose
lower border is level at the breastbone (y ~776) and rises toward each armpit (y ~730). From one height field:
  * a soft light catch across the top of each pec (the upward-facing slope; light from the upper left, as the
    rest of the picture),
  * a soft shadow under each pec where the plate turns under, plus a little occlusion just below the border,
    both rising toward the armpits,
  * the ERASE print (and the fabric) bend very slightly over the curve: projected foreshortening of the steep
    lower edge, at most a few px, done at 2x (Lanczos up, warp, area down) so the print strokes stay crisp.
Only tee pixels are changed (the dark fabric and the grey print; never skin, holes, the tee outline or the
neckline). No cleavage line (the field has only a shallow, wide dip at the sternum), no mounds (plates, not
domes: wide flat tops, a short turn-under at the lower border), no nipple marks.
"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

CEL = dict(
    Kc=(24.0, 19.5),        # light catch on the fabric (luma added at full), his right pec (image-left) / his left
    tint=(0.93, 0.97, 1.16),# cool violet catch, like the fabric's own sheen
    edge=9.0,               # the light's lower edge sits this many rows above the pec border
    edge_w=3.0,             # its transition width (cel: soft but visible)
    top=(-100.0, 48.0),     # the light fades in from v=-100 over 48 rows (soft top)
    grad=(0.50, -72.0, 56.0),  # inside the shape: 50% at the top, full near the lower edge
    gap=(14.0, 30.0),       # plain fabric at the breastbone: 0 within 14 px, full by 44 px
    out=(-8.0, 32.0),       # outer fade starts 8 px inside half_w, over 32 px (reaches the armpit seam)
    Ks=0.62,                # turn-under shadow: max darkening (fabric multiply), at the sides
    sh_in=0.30,             # ... share of it near the breastbone
    sh_h=(5.0, 13.0),       # shadow depth below the edge: 5 rows near the middle, 5+13 toward the armpits
    sh_gap=(16.0, 30.0),    # no shadow within 16 px of the breastbone (no under-curve at the centre)
    print_light=0.55, print_shade=0.55,
    fold=dict(k=7.0, ks=0.28, x=(98.0, 86.0), y1=826.0, w=1.6),   # drape folds: lighter crease + shadow beside it
    bend=2.0, A=14.0,
)

STR = {
    # A: plate depth (px, sets the slopes); Kc: light catch (luma units added at full); Ks: max darkening fraction
    # of the turn-under; ao: occlusion just below the border; bend: max print shift (px); print_shade: share of
    # the fabric's darkening the grey print takes
    'subtle': dict(A=12.0, Kc=9.0, lift=3.0, Ks=0.30, shade_h=10.0, catch_v=(-74.0, -34.0), far_side=0.8, catch_mid=0.3,
                   bend=2.0, print_shade=0.35),
    'clear':  dict(A=16.0, Kc=16.0, lift=5.0, Ks=0.45, shade_h=13.0, catch_v=(-76.0, -32.0), far_side=0.8, catch_mid=0.3,
                   bend=3.0, print_shade=0.35),
}
G = dict(
    mid_x=849.0,                    # breastbone (neck / choker centre)
    border_y=776.0,                 # lower pec border at the breastbone
    rise=46.0,                      # how far the border rises to each armpit (-> y ~730)
    half_w=(144.0, 146.0),          # breastbone -> armpit, his right (image-left), his left (image-right)
    rise_pow=1.7,
    top=-92.0, crest=-20.0, under=7.0,   # plate profile in rows relative to the border (v = y - border(x))
    sternum_dip=0.62,               # plate weight at the breastbone (shallow, wide: no cleavage line)
    light=(-0.50, -0.60, 0.62),     # the picture's key light (upper left, front)
    box=(660, 600, 1040, 860),
)


def lum(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def smooth_step(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def border(x):
    d = x - G['mid_x']
    hw = np.where(d < 0, G['half_w'][0], G['half_w'][1])
    t = np.clip(np.abs(d) / hw, 0, 1.15)
    return G['border_y'] - G['rise'] * t ** G['rise_pow']


def weight_x(x):
    d = np.abs(x - G['mid_x']); hw = np.where(x < G['mid_x'], G['half_w'][0], G['half_w'][1])
    inner = G['sternum_dip'] + (1 - G['sternum_dip']) * smooth_step(d / 34.0)
    outer = 1 - smooth_step((d - (hw - 34.0)) / 40.0)
    return inner * outer


def height(X, Y, A):
    v = Y - border(X)
    rise = smooth_step((v - G['top']) / (G['crest'] - G['top']))
    fall = 1 - smooth_step((v - G['crest']) / (G['under'] - G['crest']))
    return A * weight_x(X) * rise * fall, v


def tee_masks(I):
    L = lum(I); sat = I.max(-1) - I.min(-1)
    dark = (L < 62) & (sat < 32); prt = (L >= 55) & (L < 150) & (sat < 24)
    x0, y0, x1, y1 = G['box']
    box = np.zeros(L.shape, bool); box[y0:y1, x0:x1] = True
    t = ndi.binary_closing((dark | prt) & box, iterations=2)
    lab, n = ndi.label(t); tee = lab == lab[740, 842]
    inner = ndi.binary_erosion(tee & (dark | prt), iterations=2)        # never the outline / tears / neckline
    soft = cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 1.2) * inner
    pw = np.clip((L - 50) / 40.0, 0, 1) * prt                            # print weight
    return tee, soft, pw


def build(I, s, dbg=None):
    H, W = I.shape[:2]
    x0, y0, x1, y1 = G['box']
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    h, v = height(X, Y, s['A'])
    hy, hx = np.gradient(h)
    # cel-style shapes laid out on the same plate geometry (border rising to the armpits):
    wx = weight_x(X)
    side = np.where(X < G['mid_x'], 1.0, s['far_side'])                 # key light from the upper left
    # light catch: a soft band across the top of each pec (the up-facing part of the plate)
    band = smooth_step((v - s['catch_v'][0]) / 10.0) * (1 - smooth_step((v - s['catch_v'][1]) / 12.0))
    dmid = np.abs(X - G['mid_x'])
    split = s['catch_mid'] + (1 - s['catch_mid']) * smooth_step((dmid - 6.0) / 34.0)   # one catch per pec
    catch = s['Kc'] * band * wx * side * split
    # faint lift just above the border, then the shade where the plate turns under (crisp-ish top edge, cel)
    lift = s['lift'] * wx * smooth_step((v + 16.0) / 6.0) * (1 - smooth_step((v + 4.0) / 3.0))
    shade = s['Ks'] * wx * smooth_step((v + 2.5) / 3.0) * (1 - smooth_step((v - s['shade_h']) / 10.0))
    catch = cv2.GaussianBlur((catch + lift).astype(np.float32), (0, 0), 2.5)
    shade = cv2.GaussianBlur(shade.astype(np.float32), (0, 0), 1.2)
    tee, soft, pw = tee_masks(I)
    S = soft[y0:y1, x0:x1]; P = pw[y0:y1, x0:x1]

    # --- print/fabric bend (2x): content pulled from below where the plate turns under
    comp = np.cumsum(np.sqrt(1 + hy ** 2) - 1, axis=0)
    comp /= max(comp.max(), 1e-6)
    taper = 1 - smooth_step((v - 10.0) / 40.0)                           # back to 0 well above the hem
    dy = s['bend'] * comp * taper * np.clip(S * 1.0, 0, 1)
    dy = cv2.GaussianBlur(dy.astype(np.float32), (0, 0), 1.5)
    sub = I[y0:y1, x0:x1].astype(np.float32)
    up = cv2.resize(sub, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    dy2 = cv2.resize(dy, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR) * 2.0
    yy, xx = np.mgrid[0:up.shape[0], 0:up.shape[1]].astype(np.float32)
    w2 = cv2.remap(up, xx, yy + dy2, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    warped = cv2.resize(w2, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LANCZOS4)   # band-limited: no area blur
    moved = dy > 0.05
    bent = np.where(moved[..., None], warped, sub)

    # --- shading (fabric: additive catch + multiplicative shade; print: same shade, half the catch)
    tint = np.array([1.0, 0.97, 1.03])
    sh = shade * (1 - (1 - s['print_shade']) * P)          # the grey print darkens less than the fabric
    out = bent * (1 - sh[..., None]) + (catch * (1 - 0.5 * P))[..., None] * tint
    O = I.copy()
    O[y0:y1, x0:x1] = sub * (1 - S[..., None]) + out * S[..., None]
    info = dict(max_catch=float((catch * S).max()), max_shade=float((shade * S).max()), max_bend_px=float(dy.max()),
                changed_px=int((np.abs(np.round(O) - I).max(-1) > 0).sum()))
    if dbg:
        os.makedirs(dbg, exist_ok=True)
        Image.fromarray(np.clip(h / max(h.max(), 1e-6) * 255, 0, 255).astype(np.uint8)).save(dbg + '/height.png')
        Image.fromarray(np.clip(128 + (catch - shade * 60) * 3, 0, 255).astype(np.uint8)).save(dbg + '/shading.png')
    return O, info


def build_cel(I, c=CEL, dbg=None):
    x0, y0, x1, y1 = G['box']
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    h, v = height(X, Y, c['A'])
    hy, hx = np.gradient(h)
    d = np.abs(X - G['mid_x']); hw = np.where(X < G['mid_x'], G['half_w'][0], G['half_w'][1])
    left = X < G['mid_x']
    # --- light shape, one per pec
    lower = 1 - smooth_step((v + c['edge'] + c['edge_w'] / 2) / c['edge_w'])
    upper = smooth_step((v - c['top'][0]) / c['top'][1])
    grad = c['grad'][0] + (1 - c['grad'][0]) * smooth_step((v - c['grad'][1]) / c['grad'][2])
    xin = smooth_step((d - c['gap'][0]) / c['gap'][1])
    xout = 1 - smooth_step((d - (hw + c['out'][0])) / c['out'][1])
    K = np.where(left, c['Kc'][0], c['Kc'][1])
    light = K * lower * upper * grad * xin * xout
    light = cv2.GaussianBlur(light.astype(np.float32), (0, 0), 0.9)
    # --- turn-under shadow: from the light's lower edge down, thin and light near the breastbone, deep at the sides
    side = smooth_step((d - 30.0) / 95.0)
    depth = c['sh_h'][0] + c['sh_h'][1] * side
    top_e = smooth_step((v + c['edge'] + c['edge_w'] / 2) / c['edge_w'])
    bot_e = 1 - smooth_step((v - depth + 2.0) / 6.0)
    amt = c['Ks'] * (c['sh_in'] + (1 - c['sh_in']) * side) * smooth_step((d - c['sh_gap'][0]) / c['sh_gap'][1]) * xout
    shade = amt * top_e * bot_e
    shade = cv2.GaussianBlur(shade.astype(np.float32), (0, 0), 0.8)
    # --- drape: one faint fold per side from the lower pec toward the hem (crease light + shadow on its outer side)
    f = c['fold']; fl = np.zeros_like(light); fs = np.zeros_like(shade)
    for sgn, xo in ((-1, f['x'][0]), (1, f['x'][1])):
        xa = G['mid_x'] + sgn * xo; ya = float(border(np.array([xa]))[0]) + 6.0
        xb = G['mid_x'] + sgn * (xo - 12.0); yb = f['y1']
        t = np.clip((Y - ya) / (yb - ya), 0, 1)
        xc = xa + (xb - xa) * t
        dd = (X - xc) * sgn                           # + is outward
        along = smooth_step((Y - ya) / 10.0) * (1 - smooth_step((Y - (yb - 14.0)) / 14.0))
        fl += f['k'] * np.exp(-0.5 * (dd / f['w']) ** 2) * along
        fs += f['ks'] * np.exp(-0.5 * ((dd - 3.2) / (f['w'] * 1.3)) ** 2) * along
    light = light + cv2.GaussianBlur(fl.astype(np.float32), (0, 0), 0.6)
    shade = np.clip(shade + cv2.GaussianBlur(fs.astype(np.float32), (0, 0), 0.6), 0, 0.85)
    tee, soft, pw = tee_masks(I)
    S = soft[y0:y1, x0:x1]; P = pw[y0:y1, x0:x1]
    # --- slight print bend over the curve (as v3a, at 2x)
    comp = np.cumsum(np.sqrt(1 + hy ** 2) - 1, axis=0); comp /= max(comp.max(), 1e-6)
    taper = 1 - smooth_step((v - 10.0) / 40.0)
    dy = cv2.GaussianBlur((c['bend'] * comp * taper * np.clip(S, 0, 1)).astype(np.float32), (0, 0), 1.5)
    sub = I[y0:y1, x0:x1].astype(np.float32)
    up = cv2.resize(sub, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    dy2 = cv2.resize(dy, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR) * 2.0
    yy, xx = np.mgrid[0:up.shape[0], 0:up.shape[1]].astype(np.float32)
    w2 = cv2.remap(up, xx, yy + dy2, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    warped = cv2.resize(w2, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LANCZOS4)
    bent = np.where((dy > 0.05)[..., None], warped, sub)
    tint = np.array(c['tint'])
    sh = shade * (1 - (1 - c['print_shade']) * P)
    lt = light * (1 - (1 - c['print_light']) * P)
    out = bent * (1 - sh[..., None]) + lt[..., None] * tint
    O = I.copy()
    O[y0:y1, x0:x1] = sub * (1 - S[..., None]) + out * S[..., None]
    info = dict(max_light=float((light * S).max()), max_shade=float((shade * S).max()), max_bend_px=float(dy.max()),
                changed_px=int((np.abs(np.round(O) - I).max(-1) > 0).sum()),
                changed_outside_tee=int(((np.abs(np.round(O) - I).max(-1) > 0) & ~tee).sum()))
    if dbg:
        os.makedirs(dbg, exist_ok=True)
        Image.fromarray(np.clip(128 + light * 4 - shade * 150, 0, 255).astype(np.uint8)).save(dbg + '/shading.png')
    return O, info


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--strength', default='cel', choices=['cel'] + list(STR)); ap.add_argument('--debug')
    a = ap.parse_args()
    I = np.asarray(Image.open(a.inp).convert('RGB')).astype(np.float32)
    if a.strength == 'cel': O, info = build_cel(I, CEL, a.debug)
    else: O, info = build(I, STR[a.strength], a.debug)
    Image.fromarray(np.clip(np.round(O), 0, 255).astype(np.uint8)).save(a.out)
    print(json.dumps(dict(strength=a.strength, params=CEL if a.strength == 'cel' else STR[a.strength], **info)))
