"""R1E: R1 (fixed) + smiling eyes by pixel warp only.
Upper lid band (liner, lid, lashes) slides down by du(x); lower lid band (line, rim, lashes, cheek skin) slides up by dl(x).
The eye interior (iris, pupil, sclera) is not moved: the lids cover a little more of it. Catchlights are carried down with the upper lid
so they keep their place just under it. Writes only under mouth3/ (and /dev/shm/m3b)."""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import PchipInterpolator
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
OUT = SCR + '/mouth3'
SRC = OUT + '/options/R1/front.png'
DST = OUT + '/options/R1E/front.png'

def sm(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

# eye boxes, corners (outer/inner as image x) and lift amounts
EYES = {
    'R': dict(box=(728, 352, 812, 414), xa=738, xb=803, pupil=(776, 376), pr=7, du=2.5, dl=2.6, ramp=15, up_taper=(7, 20), lo_taper=(3, 15)),
    'L': dict(box=(856, 336, 942, 400), xa=867, xb=932, pupil=(897.5, 363), pr=7, du=2.5, dl=3.0, ramp=15, up_taper=(7, 20), lo_taper=(3, 15)),
}
P = json.load(open(OUT + '/tools/eyes_r1e.json')) if os.path.exists(OUT + '/tools/eyes_r1e.json') else {}
for k in EYES:
    EYES[k].update(P.get(k, {}))

def lum(a):
    return a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)

def lids(a, e):
    """per-column y_up (first interior row under the upper liner) and y_lo (first row of the lower lid line).
    Scans up and down from inside the eye; pupil columns are interpolated."""
    x0, y0, x1, y1 = e['box']
    L = lum(a); A = a.astype(int)
    px, py = e['pupil']
    xs, yu, yl = [], [], []
    for x in range(e['xa'] + 2, e['xb'] - 1):
        rgb = A[:, x]
        white = lambda y: L[y, x] > 170 and abs(rgb[y, 0] - rgb[y, 2]) < 25
        liner = lambda y: L[y, x] < 22 and abs(int(rgb[y, 2]) - int(rgb[y, 1])) < 12
        # a start row inside the eye: the lowest white row of the rim, then step up into the eye
        ws = [y for y in range(y0, y1) if white(y)]
        if not ws:
            continue
        ylo = ws[-1] + 1
        # walk up from just above the rim through white / iris until the liner
        y = ws[-1]
        while y > y0 and not (liner(y) and all(L[y - j, x] < 30 for j in range(1, 4))):
            y -= 1
        # if we stopped in the pupil (black but surrounded by iris), keep going up through it
        xs.append(x); yu.append(y + 1); yl.append(ylo)
    xs, yu, yl = map(np.array, (xs, yu, yl))
    ok = np.abs(xs - px) > e['pr']
    fu = PchipInterpolator(xs[ok], yu[ok]); fl = PchipInterpolator(xs, yl)
    if 'yu_pts' in e:   # measured by hand from the liner/iris boundary (the iris is as dark as the liner in places)
        q = np.array(e['yu_pts'], float); fu = PchipInterpolator(q[:, 0], q[:, 1])
    return xs, yu, yl, fu, fl

def warp_eye(a, e, SS=4):
    x0, y0, x1, y1 = e['box']
    xs, yu_raw, yl_raw, fu, fl = lids(a, e)
    reg = a[y0:y1, x0:x1].astype(np.float32)
    H, W = reg.shape[:2]
    up = cv2.resize(reg, (W * SS, H * SS), interpolation=cv2.INTER_CUBIC)
    # output sample positions in image coords
    ox = x0 + (np.arange(W * SS) + 0.5) / SS - 0.5
    oy = y0 + (np.arange(H * SS) + 0.5) / SS - 0.5
    OX, OY = np.meshgrid(ox, oy)
    xa, xb, rp = e['xa'], e['xb'], e['ramp']
    wx_u = sm((OX - xa) / rp) * sm((xb - OX) / rp)
    wx_l = sm((OX - xa) / rp) * sm((xb - OX) / rp)
    du = e['du'] * wx_u; dl = e['dl'] * wx_l
    xc = np.clip(OX, xs.min(), xs.max())
    YU = fu(xc); YL = fl(xc)
    # upper band: full shift from (YU - t0) down to the lid edge, fading to 0 at YU - t1
    t0, t1 = e['up_taper']
    w_up = np.where(OY <= YU + du, sm((OY - (YU - t1)) / (t1 - t0)), 0.0)
    # lower band: full shift from the lid line to YL + t0, fading to 0 at YL + t1
    s0, s1 = e['lo_taper']
    w_lo = np.where(OY >= YL - dl, sm(((YL + s1) - OY) / (s1 - s0)), 0.0)
    # outside the eye's x span, nothing moves
    inx = (OX > xa) & (OX < xb)
    SY = OY - du * w_up * inx + dl * w_lo * inx
    SX = OX
    mx = ((SX - x0 + 0.5) * SS - 0.5).astype(np.float32)
    my = ((SY - y0 + 0.5) * SS - 0.5).astype(np.float32)
    w = cv2.remap(up, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    small = w.reshape(H, SS, W, SS, 3).mean(axis=(1, 3))
    moved = (np.abs(SY - OY) > 0.02).reshape(H, SS, W, SS).any(axis=(1, 3))
    return small, moved, dict(xs=xs.tolist(), yu=yu_raw.tolist(), yl=yl_raw.tolist())

def catchlights(a, e):
    """bright specks inside the iris disc (lum > 120), as a list of (x, y)."""
    px, py = e['pupil']
    L = lum(a)
    pts = []
    for y in range(int(py) - 14, int(py) + 14):
        for x in range(int(px) - 14, int(px) + 14):
            if np.hypot(x - px, y - py) < 13 and L[y, x] > 120:
                rgb = a[y, x].astype(int)
                pts.append((x, y, int(L[y, x])))
    return pts

def main():
    a = np.asarray(Image.open(SRC).convert('RGB')).copy()
    out = a.astype(np.float32).copy()
    info = {}
    for k, e in EYES.items():
        small, moved, li = warp_eye(a, e)
        x0, y0, x1, y1 = e['box']
        out[y0:y1, x0:x1] = np.where(moved[..., None], small, out[y0:y1, x0:x1])
        for (cx, cy, cw, ch_) in e.get('catch', []):
            d = int(round(e['du']))
            patch = a[cy:cy + ch_, cx:cx + cw].astype(np.float32)
            L = lum(patch); al = np.clip((L - 40) / 90.0, 0, 1)[..., None]
            tgt = out[cy + d:cy + d + ch_, cx:cx + cw]
            out[cy + d:cy + d + ch_, cx:cx + cw] = tgt * (1 - al) + patch * al
        info[k] = dict(lids=li, du=e['du'], dl=e['dl'], catchlights=catchlights(a, e))
    res = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    # canon pixels everywhere outside the eye boxes (and the mouth, which is R1's)
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    Image.fromarray(res).save(DST)
    json.dump(info, open(OUT + '/options/R1E/eyes_info.json', 'w'))
    ch = np.any(res != a, 2); ys, xs_ = np.where(ch)
    print('changed vs R1', int(ch.sum()), [int(xs_.min()), int(ys.min()), int(xs_.max()), int(ys.max())])

if __name__ == '__main__':
    main()
