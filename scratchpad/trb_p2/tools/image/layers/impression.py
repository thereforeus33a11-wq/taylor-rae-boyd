"""Shirt impression layer (decision AS): soft nipple points + faint horizontal barbell ridges seen THROUGH the
black jersey tee. No metal colour, no glint, no outline: only fabric relief (sheen/fold shading) and a very
slight bend of the ERASE print. Three strengths.

Model: a small height field under the fabric (nipple bump + bar + two ball ends) is low-pass filtered by the
fabric (thicker or looser fabric = wider blur, lower amplitude). Its normals are lit with the canon's key light
(front, above, a touch from image-left). Positive light change -> sheen, negative -> shade. The print is
warped by a tiny outward stretch around each point.
"""
import numpy as np, cv2, json, os
from PIL import Image, ImageDraw

import os, sys
A = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work folder (src/clothed_front_v2.png, work/, layers/)')
O = A + '/impression'
os.makedirs(O, exist_ok=True)
man = json.load(open(A + '/layers/manifest.json'))
byname = {l['name']: l for l in man['layers']}
src = np.asarray(Image.open(A + '/src/clothed_front_v2.png').convert('RGB')).astype(np.float64)
H, W, _ = src.shape
tee_rgba = np.asarray(Image.open(A + '/' + byname['TEE']['file'])).astype(np.float64)
tee_a = tee_rgba[..., 3] / 255.0
tee_core = cv2.erode((tee_a > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float64)

# nipple estimate (see REPORT section 3.1 for how): level, 78 px either side of the body midline
MID_X = 843.0
NIP = {'hisright': (765.0, 747.0), 'hisleft': (921.0, 747.0)}
BAR_HALF = 8.5      # ball centres +-8.5 px (~14 mm bar at ~13.6 px/cm)
SIG_NIP = 3.0       # nipple ~0.9 cm wide
LIGHT = np.array([-0.32, -0.5, 1.0]); LIGHT /= np.linalg.norm(LIGHT)

LEVELS = {
    # blur: fabric low-pass (px); tent: radius of the fabric tent around the point (px); amp: height;
    # sheen/shade: max alpha of the catch light / shadow; stretch: max print shift (px); folds: tension folds
    'barely_there': dict(blur=2.4, tent=11.0, amp=1.0, sheen=0.10, shade=0.13, stretch=0.4, folds=0.0),
    'subtle': dict(blur=1.8, tent=9.5, amp=1.0, sheen=0.22, shade=0.27, stretch=0.8, folds=0.0),
    'visible_tight_top': dict(blur=1.2, tent=8.0, amp=1.0, sheen=0.38, shade=0.45, stretch=1.3, folds=1.0),
}
SHEEN_RGB = np.array([150.0, 140.0, 156.0])   # grey-violet catch light on black plum-tinted jersey
SHADE_RGB = np.array([6.0, 5.0, 7.0])

yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)


def height_field(lv):
    """fabric surface height (arbitrary units) over each nipple: a soft tent (the jersey spanning the point),
    the nipple tip, and the barbell felt as a short horizontal widening with two tiny ball points
    ('three bumps, middle biggest')."""
    h = np.zeros((H, W))
    R = lv['tent']
    for side, (cx, cy) in NIP.items():
        x0, x1, y0, y1 = int(cx - 60), int(cx + 61), int(cy - 60), int(cy + 61)
        dx, dy = xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy
        # tent: anisotropic cone, wider along the bar
        rr = np.sqrt((np.maximum(np.abs(dx) - 0.25 * BAR_HALF, 0)) ** 2 + dy ** 2)
        tent = np.clip(1 - rr / R, 0, 1) ** 1.8
        tip = np.exp(-(dx ** 2 + dy ** 2) / (2 * 2.2 ** 2))
        balls = sum(np.exp(-((dx - s_ * BAR_HALF) ** 2 + dy ** 2) / (2 * 1.4 ** 2)) for s_ in (-1, 1))
        bar = np.exp(-(dy ** 2) / (2 * 0.9 ** 2)) * (np.abs(dx) <= BAR_HALF)
        hh = 1.2 * tent + 1.3 * tip + 0.38 * balls + 0.12 * bar
        if lv['folds'] > 0:
            out = -1.0 if side == 'hisright' else 1.0          # image direction of "outward"
            for ang_deg, length, w in ((100, 16, 0.28), (72, 10, 0.14)):   # drape down from the point, small inward pull
                a_ = np.radians(ang_deg)
                ux, uy = np.cos(a_) * out, np.sin(a_)
                t = dx * ux + dy * uy
                n = -dx * uy + dy * ux
                fold = np.exp(-(n ** 2) / (2 * 2.0 ** 2)) * np.clip((t - 5) / 4.0, 0, 1) * np.exp(-np.clip(t - 5, 0, None) / length)
                hh += lv['folds'] * w * fold
        h[y0:y1, x0:x1] += hh
    h = cv2.GaussianBlur(h, (0, 0), lv['blur']) * lv['amp']
    return h * tee_core


def relief_layer(h, lv):
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    d = (n @ LIGHT) - LIGHT[2]                           # change in lambert vs flat fabric
    hv = LIGHT + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv)
    spec = np.clip(n @ hv, 0, 1) ** 30 - hv[2] ** 30     # small soft catch near the tip (jersey sheen)
    d = d + 0.9 * spec
    dmax = max(d.max(), 1e-6)
    dmin = min(d.min(), -1e-6)
    a_sheen = np.clip(d / dmax, 0, 1) ** 1.2 * lv['sheen'] * tee_a
    a_shade = np.clip(d / dmin, 0, 1) ** 1.2 * lv['shade'] * tee_a
    rgba = np.zeros((H, W, 4))
    use_sheen = a_sheen >= a_shade
    rgba[..., :3] = np.where(use_sheen[..., None], SHEEN_RGB, SHADE_RGB)
    rgba[..., 3] = np.where(use_sheen, a_sheen, a_shade)
    return rgba, d


def print_bend(h, lv):
    """warp the tee pixels (incl. the print) by a tiny outward stretch around each point."""
    hb = cv2.GaussianBlur(h, (0, 0), 3.0)
    gy, gx = np.gradient(hb)
    m = np.max(np.hypot(gx, gy)) + 1e-9
    k = lv['stretch'] / m
    mapx = (xx + k * gx).astype(np.float32)               # sample nearer the centre -> local magnification
    mapy = (yy + k * gy).astype(np.float32)
    warped = cv2.remap(tee_rgba.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    disp = np.hypot(k * gx, k * gy)
    region = (disp > 0.02).astype(np.float64)
    region = cv2.GaussianBlur(cv2.dilate(region, np.ones((5, 5))), (0, 0), 1.5) * tee_core
    patch = np.zeros((H, W, 4))
    patch[..., :3] = warped[..., :3]
    patch[..., 3] = region * 255.0
    return patch, float(disp.max())


def over(base, rgba):
    a = rgba[..., 3:4] / 255.0 if rgba[..., 3].max() > 1.0 else rgba[..., 3:4]
    return base * (1 - a) + rgba[..., :3] * a


results = {}
crops = {}
for name, lv in LEVELS.items():
    h = height_field(lv)
    rel, d = relief_layer(h, lv)
    patch, maxdisp = print_bend(h, lv)
    rel8 = np.dstack([np.round(rel[..., :3]), np.round(rel[..., 3] * 255)]).clip(0, 255).astype(np.uint8)
    rel8[rel8[..., 3] == 0] = 0
    pat8 = np.round(patch).clip(0, 255).astype(np.uint8)
    pat8[pat8[..., 3] == 0] = 0
    Image.fromarray(rel8, 'RGBA').save(f'{O}/relief_{name}.png')
    Image.fromarray(pat8, 'RGBA').save(f'{O}/printbend_{name}.png')
    out = over(over(src, pat8.astype(np.float64)), rel8.astype(np.float64))
    out8 = np.round(out).clip(0, 255).astype(np.uint8)
    Image.fromarray(out8).save(f'{O}/front_v2_impression_{name}.png')
    diff = np.abs(out8.astype(int) - src.astype(int)).max(2)
    ys, xs = np.nonzero(diff > 0)
    results[name] = dict(params=lv, changed_px=int((diff > 0).sum()), changed_px_gt3=int((diff > 3).sum()),
                         max_level_change=int(diff.max()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                         changed_outside_tee=int(((diff > 0) & (tee_a < 0.01)).sum()), max_print_shift_px=round(maxdisp, 2),
                         relief_alpha_max=round(float(rel[..., 3].max()), 3))
    crops[name] = out8

json.dump(dict(nipple_estimate=NIP, midline_x=MID_X, bar_half_px=BAR_HALF, light=LIGHT.round(3).tolist(), levels=results),
          open(O + '/IMPRESSION.json', 'w'), indent=1)
print(json.dumps(results, indent=1))
