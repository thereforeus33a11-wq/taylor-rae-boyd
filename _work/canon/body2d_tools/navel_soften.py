"""navel_soften.py: the navel with the skull barbell off reads as a small vertical slit with a rounded top, not a sharp
upward spike (art review: the canon describes a small vertical slit/dimple).

The lower end of his navel shows below the barbell in body.jpg and is kept. Above it, inside the barbell's opaque
footprint (seen only with the barbell off), the hollow is redrawn from that lower end: its darkness profile across
the row where it is fully his own pixels (softened by a 1-2-1 blur across), narrowed toward the top on an elliptical
cap (rounded, not pointed) and fading to nothing at the top, over his skin's own vertical shading (the row above the
hollow, levelled to each row's sides).
Only skin_navel_under changes.

usage: python3 navel_soften.py --under B2/under --app B2/app --out DIR [--write]"""
import argparse, hashlib, json, os, shutil, sys
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--under', required=True)
ap.add_argument('--app', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--write', action='store_true')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
R = json.load(open(os.path.join(a.app, 'rig', 'rig.json')))['layers']
atl = [np.asarray(Image.open(os.path.join(a.app, 'rig', t['file'])).convert('RGBA')) for t in R['atlases']]
W, H = R['frame']; T = R['tile']
BG = np.array(R['bg'], np.float64)


def part(n):
    out = np.zeros((H, W, 4), np.uint8)
    for k, ax, ay, fx, fy in R['parts'][n].get('tiles') or []:
        tw, th = min(T, W - fx), min(T, H - fy)
        out[fy:fy + th, fx:fx + tw] = atl[k][ay:ay + th, ax:ax + tw]
    return out


UFILE = os.path.join(a.under, 'navel', 'skin_navel_under.png')
U = np.asarray(Image.open(UFILE).convert('RGBA')).copy()
SK = part('p_navel_skull')
drawn = [n for n, e in sorted(R['parts'].items(), key=lambda kv: kv[1]['z']) if e.get('tiles')]
box = (820, 980, 860, 1016)
x0, y0, x1, y1 = box


def comp(names, over):
    c = np.zeros((y1 - y0, x1 - x0, 3)) + BG
    for n in names:
        im = (over[n] if n in over else part(n))[y0:y1, x0:x1].astype(np.float64)
        al = im[..., 3:4] / 255
        c = c * (1 - al) + im[..., :3] * al
    return c


off_names = [n for n in drawn if n != 'p_navel_skull']
off = comp(off_names, {'skin_navel_under': U})
px = lambda y, x: off[y - y0, x - x0]
SIDE_L, SIDE_R = (832, 834), (847, 850)
side = lambda y: np.concatenate([off[y - y0, SIDE_L[0] - x0:SIDE_L[1] - x0], off[y - y0, SIDE_R[0] - x0:SIDE_R[1] - x0]]).mean(0)
SHADE_ROW, BASE_ROW, TOP = 989, 1005, 992          # skin shading above the hollow; his own lower end; the new top
CX_TOP = 839.0
xs = np.arange(833, 849)
shade = np.array([px(SHADE_ROW, x) for x in xs])
base_line = lambda y: shade + (side(y) - side(SHADE_ROW))
dark = np.clip(base_line(BASE_ROW) - np.array([px(BASE_ROW, x) for x in xs]), 0, None)     # per column, per channel
soft = dark.copy()                                  # a little softer across, for the part above his own pixels
soft[1:-1] = 0.25 * dark[:-2] + 0.5 * dark[1:-1] + 0.25 * dark[2:]
wsum = dark.mean(1)
cx_base = float((xs * wsum).sum() / wsum.sum())
U2 = U.copy()
changed = 0
for y in range(TOP - 3, BASE_ROW):
    t = (y - TOP) / (BASE_ROW - TOP)
    s = float(np.sqrt(max(0.0, 1 - (1 - t) ** 2))) if t > 0 else 0.0        # elliptical cap: 0 at the top, 1 at the base
    k = max(t, 0) ** 0.6                                                  # lighter toward the top, to nothing
    cx = CX_TOP + (cx_base - CX_TOP) * max(t, 0)
    bl = base_line(y)
    for i, x in enumerate(xs):
        if SK[y, x, 3] < 255 or U[y, x, 3] == 0:
            continue
        if s > 0.05:
            u = cx_base + (x - cx) / s
            d = np.array([np.interp(u, xs, soft[:, c], left=0, right=0) for c in range(3)])
        else:
            d = np.zeros(3)
        v = bl[i] - k * d
        U2[y, x, :3] = np.clip(np.round(v), 0, 255).astype(np.uint8)
        U2[y, x, 3] = 255
        changed += 1
off2 = comp(off_names, {'skin_navel_under': U2})
dressed = comp([n for n in drawn if n != 'skin_navel_under'], {})


def up(img, sc):
    im = Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8))
    return im.resize((im.width * sc, im.height * sc), Image.NEAREST)


sheet = np.concatenate([dressed, np.full((y1 - y0, 1, 3), 255.0), off, np.full((y1 - y0, 1, 3), 255.0), off2], 1)
up(sheet, 8).save(os.path.join(a.out, 'navel_dressed_old_new_8x.png'))
p = os.path.join(a.out, 'skin_navel_under.png')
U2[U2[..., 3] == 0, :3] = 0
Image.fromarray(U2, 'RGBA').save(p, optimize=True)
rep = {'changed_px': changed, 'top_row': TOP, 'base_row': BASE_ROW, 'md5': hashlib.md5(open(p, 'rb').read()).hexdigest(),
       'was': hashlib.md5(open(UFILE, 'rb').read()).hexdigest()}
if a.write:
    shutil.copyfile(p, UFILE)
    rep['written'] = True
json.dump(rep, open(os.path.join(a.out, 'navel_soften.json'), 'w'), indent=1)
print(json.dumps(rep))
