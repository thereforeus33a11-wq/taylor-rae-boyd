"""Second registration stage: pin the face features that must not move (nose tip + septum ring; for lip-sync and
eye-state variants also the visible eye) back onto the neutral with a small, smooth local warp.

The global ECC fit (register.py) lines up the head (hair, ears). Seedream sometimes redraws the face interior a few px
higher or lower (the nose and eyes slide inside a fixed head outline). Here each anchor is found by normalised
cross-correlation of the neutral's template in a +-36 px window (1280 scale), and the variant is remapped with a
Gaussian-weighted displacement field centred on each anchor (zero far from it), twice (the second pass removes the
residual). Anchors whose patch content changes with the expression (eyes in x_/c_/e_ variants) are only measured.

python3 pin.py <slot>=<reg file> [...]   ->  face/aligned/<slot>.png and face/aligned/pin_report.json (merged)"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
ROOT = os.environ.get('TAYLOR_RIG_WORK') or sys.exit('set TAYLOR_RIG_WORK to the rig work folder (face/, body/, rig/)'); FACE = os.path.join(ROOT, 'face')
OUT = os.path.join(FACE, 'aligned'); os.makedirs(OUT, exist_ok=True)
base = np.asarray(Image.open(os.path.join(FACE, 'head1280.png')).convert('RGB')).astype(np.float32)
H, W = base.shape[:2]
c = lambda x, y: ((x - 525) * 2, (y - 40) * 2)
g = lambda a: cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
gb = g(base)
# name: (centre in 1280 coords, template half size (w,h), warp sigma)
ANCH = {'nose': (c(842, 433), (34, 24), 52), 'eye_img_right': (c(905, 368), (60, 34), 70),
        'eye_img_left': (c(772, 378), (40, 26), 60), 'moles': (c(931, 397), (20, 22), 0), 'browbar': (c(921, 318), (16, 18), 0),
        'ear_L': (c(995, 400), (40, 44), 0), 'crown': (c(884, 150), (50, 50), 0)}
SEARCH = 36


def find(a, name):
    (x, y), (w, h), _ = ANCH[name]; x, y = int(x), int(y)
    t = gb[y - h:y + h, x - w:x + w]
    s = g(a)[y - h - SEARCH:y + h + SEARCH, x - w - SEARCH:x + w + SEARCH]
    r = cv2.matchTemplate(s, t, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(r)
    # sub-pixel peak by parabola fit
    px, py = loc
    def sub(v_m, v_0, v_p): d = v_m - 2 * v_0 + v_p; return 0.0 if abs(d) < 1e-9 else 0.5 * (v_m - v_p) / d
    dx = sub(r[py, px - 1], r[py, px], r[py, px + 1]) if 0 < px < r.shape[1] - 1 else 0
    dy = sub(r[py - 1, px], r[py, px], r[py + 1, px]) if 0 < py < r.shape[0] - 1 else 0
    return round(float(px + dx - SEARCH), 2), round(float(py + dy - SEARCH), 2), round(float(mx), 3)


def warp(a, disp):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx, my = xx.copy(), yy.copy()
    for name, (dx, dy) in disp.items():
        (x, y), _, sig = ANCH[name]
        w = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig ** 2))
        mx += dx * w; my += dy * w
    return cv2.remap(a, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def pin(slot, path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    use = ['nose'] + (['eye_img_right', 'eye_img_left'] if slot.startswith('v_') else [])
    before = {k: find(a, k) for k in ANCH}
    out = a.copy(); applied = {}
    for it in range(2):
        disp = {}
        for k in use:
            dx, dy, sc = find(out, k)
            if sc > 0.55 and (dx * dx + dy * dy) ** .5 > 0.6:
                disp[k] = (dx, dy)
        if not disp: break
        out = warp(out, disp)
        for k, v in disp.items():
            p = applied.get(k, (0, 0)); applied[k] = (round(float(p[0] + v[0]), 2), round(float(p[1] + v[1]), 2))
    after = {k: find(out, k) for k in ANCH}
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(OUT, slot + '.png'))
    return {'src': os.path.relpath(path, FACE), 'pinned': use, 'applied_px1280': applied, 'before': before, 'after': after}


if __name__ == '__main__':
    rp = os.path.join(OUT, 'pin_report.json')
    rep = json.load(open(rp)) if os.path.exists(rp) else {}
    for arg in sys.argv[1:]:
        slot, _, path = arg.partition('=')
        r = pin(slot, path); rep[slot] = r
        f = lambda d: ' '.join(f"{k}:{v[0]:+.1f},{v[1]:+.1f}({v[2]:.2f})" for k, v in d.items() if k in ('nose', 'eye_img_right', 'eye_img_left', 'moles'))
        print(f"{slot:12s} applied {r['applied_px1280']}\n   before {f(r['before'])}\n   after  {f(r['after'])}")
    json.dump(rep, open(rp, 'w'), indent=1)
