"""closed_studfree.py: the blink plates without the brow bar's edge pixels.

Two closed-eye plates (plates/closed_annoyed.png, plates/closed_shy.png) reach up to the lower ball of his brow bar,
and their feathered top edge kept a few pixels of the ball's dark rim and light ring. With the brow bar out, a blink in
those two expressions drew a fleck there. The ball's footprint is where that expression's plate with the studs differs
from its stud-free plate (by 3+ levels), grown by 1 px; each pixel of a closed plate inside it that stands out from its
row (the alpha-weighted mean of 3 columns either side of the sprite's box, interpolated across it; one side when the
other is empty) by more than 3 levels takes the row's value; alpha is kept. A plate is mended only when it carries the
ball: over the ball's rim (9+ levels) the blink drawn over the stud-free plate differs from it by more than 3 levels.
That is closed_annoyed and closed_shy; in the others the pixels near the ball are their own lid drawing.
Output: OUT/closed_<expr>.png, OUT/closed.json, OUT/closed_8x.png (old over the stud-free plate | new over it).
install_layers.py puts OUT/closed_*.png in faceBase as plates/closed_<expr>.png.

usage: python3 closed_studfree.py --app B2/app --out B2/under/face/closed"""
import argparse, hashlib, json, math, os
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--app', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
R = os.path.join(a.app, 'rig')
rig = json.load(open(os.path.join(R, 'rig.json')))
px0, py0 = rig['plate_box'][:2]
brow = rig['layers']['face']['p_brow']
spr = np.asarray(Image.open(os.path.join(R, brow['sprite'])).convert('RGBA'))
sh, sw = spr.shape[:2]
rep = {}
rows = []
for expr in sorted(rig['closed']):
    c = np.asarray(Image.open(os.path.join(R, 'plates', 'closed_%s.png' % expr)).convert('RGBA')).astype(np.float64)
    ax, ay = brow['plates'].get(expr, brow['plates']['neutral'])
    fx0 = int(math.floor(ax - brow['pivot'][0] - px0)); fy0 = int(math.floor(ay - brow['pivot'][1] - py0))
    fx1, fy1 = fx0 + sw, fy0 + sh + 2
    if not (c[fy0:fy1, fx0:fx1, 3] > 0).any():
        continue
    so = np.asarray(Image.open(os.path.join(R, 'plates', '%s.png' % expr)).convert('RGBA')).astype(np.float64)
    sf = np.asarray(Image.open(os.path.join(R, 'layers', 'face', 'plates', '%s.png' % expr)).convert('RGBA')).astype(np.float64)
    foot = np.zeros(c.shape[:2], bool)
    foot[fy0:fy1, fx0:fx1 + 1] = np.abs(so - sf)[fy0:fy1, fx0:fx1 + 1, :3].max(-1) > 2
    grown = foot.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            grown |= np.roll(np.roll(foot, dy, 0), dx, 1)
    # a plate carries the ball when, over the ball's rim (stud plate 9+ levels off the stud-free one), the blink drawn
    # over the stud-free plate differs from it by more than 3 levels; elsewhere a plate's own lid drawing stays as it is
    rim = np.zeros(c.shape[:2], bool)
    rim[fy0:fy1, fx0:fx1 + 1] = np.abs(so - sf)[fy0:fy1, fx0:fx1 + 1, :3].max(-1) > 8
    al = c[..., 3:4] / 255
    shown = np.abs(sf[..., :3] * (1 - al) + c[..., :3] * al - sf[..., :3]).max(-1)
    if not (rim & (c[..., 3] > 0) & (shown > 3)).any():
        continue
    new = c.copy()
    fixed = []
    for y in range(fy0, fy1):
        def side(x_lo, x_hi):
            s = c[y, x_lo:x_hi]
            w = s[:, 3]
            return (s[:, :3] * w[:, None]).sum(0) / w.sum() if w.sum() > 0 else None
        lft, rgt = side(fx0 - 3, fx0), side(fx1 + 1, fx1 + 4)
        if lft is None and rgt is None:
            continue
        lft = rgt if lft is None else lft
        rgt = lft if rgt is None else rgt
        for x in range(fx0, fx1 + 1):
            if c[y, x, 3] == 0 or not grown[y, x]:
                continue
            t = (x - (fx0 - 2)) / ((fx1 + 2) - (fx0 - 2))
            base = lft * (1 - t) + rgt * t
            if np.abs(c[y, x, :3] - base).max() > 3:
                new[y, x, :3] = base
                fixed.append([x, y, int(c[y, x, 3]), int(round(np.abs(c[y, x, :3] - base).max()))])
    if not fixed:
        continue
    out = np.clip(np.round(new), 0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    p = os.path.join(a.out, 'closed_%s.png' % expr)
    Image.fromarray(out, 'RGBA').save(p, optimize=True)
    # what a blink shows there: the plate over the stud-free expression plate, before and after
    base = np.asarray(Image.open(os.path.join(R, 'layers', 'face', 'plates', '%s.png' % expr)).convert('RGBA')).astype(np.float64)
    def over(top):
        al = top[..., 3:4] / 255
        return base[..., :3] * (1 - al) + top[..., :3] * al
    o_old, o_new = over(c), over(out.astype(np.float64))
    vis = np.abs(o_old - o_new).max(-1)
    box = (fx0 - 6, fy0 - 2, fx1 + 7, fy1 + 4)
    crop = lambda im: im[box[1]:box[3], box[0]:box[2]]
    rows.append(np.concatenate([crop(o_old), np.full((box[3] - box[1], 1, 3), 255.0), crop(o_new)], 1))
    rep[expr] = {'pixels': len(fixed), 'fixed': fixed, 'shown_change_max': round(float(vis.max()), 1),
                 'md5': hashlib.md5(open(p, 'rb').read()).hexdigest(),
                 'was': hashlib.md5(open(os.path.join(R, 'plates', 'closed_%s.png' % expr), 'rb').read()).hexdigest()}
if rows:
    w = max(r.shape[1] for r in rows)
    sheet = np.concatenate([np.pad(r, ((0, 2), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows], 0)
    im = Image.fromarray(np.clip(np.round(sheet), 0, 255).astype(np.uint8))
    im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(os.path.join(a.out, 'closed_8x.png'))
json.dump(rep, open(os.path.join(a.out, 'closed.json'), 'w'), indent=1)
print(json.dumps({k: {kk: v[kk] for kk in ('pixels', 'shown_change_max', 'md5')} for k, v in rep.items()}))
