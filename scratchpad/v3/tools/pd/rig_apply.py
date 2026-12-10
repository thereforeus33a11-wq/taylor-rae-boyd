# rig_apply.py: put the locked piercing look on his phone-rig face plates and mouth sprites (1x, canon coordinates).
#   * neutral plate (holds the canon's own pixels): exact transplant of the changed pixels from the finished front.
#   * every other plate / mouth sprite (model-drawn expressions): the studs move with the lip and the brow, so each
#     black ball is FOUND on that image (dark round blob near its expected place) and REPAINTED with balls.stud at the
#     found centre; the septum (pinned to the canon, never moves) gets the front's septum as a decal: jewellery
#     pixels copied, skin pixels (its contact shadow) multiplied by the front/canon ratio.
#   * alpha is never touched; pieces under alpha 0 are skipped; ear hoops / helix / navel are not on plates (body.jpg).
# Usage: python3 rig_apply.py --out OUTDIR [--front FRONT.png] [--rig RIGDIR] [--plates neutral smile ...] [--mouths A O ...]
#        (no --plates / --mouths = all of them). Writes OUTDIR/plates/<name>.png, OUTDIR/mouths/<X>.png, OUTDIR/rig_report.json
import sys, os, json, glob, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pd_common import *
import balls as B
from paintlib import lineart, skin

STUD = dict(shadow=(0.74, 0.58, 0.60), contact=dict(dx=0.85, dy=1.05, grow=0.4, blur=0.3, k=1.0))
SB = (816, 417, 861, 452)                     # septum decal box (canon px)

def is_canon(rgb, origin, canon, box, tol=2):
    x0, y0, x1, y1 = box; ox, oy = origin
    a = rgb[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; c = canon[y0:y1, x0:x1]
    return a.shape == c.shape and (np.abs(a - c).max(-1) <= tol).mean() > 0.97

def blobs(rgb, alpha, origin, win):
    """dark, small, round blobs (black ball candidates) fully inside win = (x0, y0, x1, y1) canon px.
    Returns [(cx, cy, core_radius)] in canon px (centre weighted by darkness)."""
    ox, oy = origin
    x0, y0 = int(max(win[0] - ox, 0)), int(max(win[1] - oy, 0)); x1, y1 = int(min(win[2] - ox, rgb.shape[1])), int(min(win[3] - oy, rgb.shape[0]))
    sub = rgb[y0:y1, x0:x1]; L = luma(sub)
    dark = (L < 85) & (np.abs(sub[..., 0] - sub[..., 2]) < 45) & (alpha[y0:y1, x0:x1] > 0)
    lab, n = ndi.label(dark, structure=np.ones((3, 3)))
    out = []
    for i in range(1, n + 1):
        comp = lab == i; area = comp.sum(); ys, xs = np.nonzero(comp)
        w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
        if not (8 <= area <= 70 and w <= 10 and h <= 10 and area / (w * h) > 0.45): continue
        if xs.min() == 0 or ys.min() == 0 or xs.max() == comp.shape[1] - 1 or ys.max() == comp.shape[0] - 1: continue
        wt = np.clip(110 - L, 0, None) * comp
        cx = (wt * (np.arange(comp.shape[1])[None] + 0.5)).sum() / wt.sum() + x0 + ox
        cy = (wt * (np.arange(comp.shape[0])[:, None] + 0.5)).sum() / wt.sum() + y0 + oy
        out.append((cx, cy, np.sqrt(area / np.pi)))
    return out

def find_ball(rgb, alpha, origin, exp, sx=15, sy=18):
    """the candidate nearest to exp: (cx, cy, core_r, distance) or None"""
    c = blobs(rgb, alpha, origin, (exp[0] - sx, exp[1] - sy, exp[0] + sx, exp[1] + sy))
    if not c: return None
    b = min(c, key=lambda t: np.hypot(t[0] - exp[0], t[1] - exp[1]))
    return (b[0], b[1], b[2], float(np.hypot(b[0] - exp[0], b[1] - exp[1])))

def find_brow_pair(rgb, alpha, origin, top, bot, sx=8, sy=20):
    """the two brow balls move together with the brow: the pair (one above the other, 11-18 px apart, |dx| < 4)
    whose midpoint is nearest to the canon midpoint"""
    c = blobs(rgb, alpha, origin, (top[0] - sx, top[1] - sy, bot[0] + sx, bot[1] + sy))
    mid = ((top[0] + bot[0]) / 2, (top[1] + bot[1]) / 2); best = None
    for a in c:
        for b in c:
            if not (11 <= b[1] - a[1] <= 18 and abs(b[0] - a[0]) < 4): continue
            d = np.hypot((a[0] + b[0]) / 2 - mid[0], (a[1] + b[1]) / 2 - mid[1])
            if best is None or d < best[2]: best = (a, b, d)
    return best

def septum_decal(rgb, origin, front, canon):
    """the septum never moves (pinned to the canon on every plate): copy the front's jewellery pixels, multiply skin
    pixels by the front/canon ratio (keeps each plate's own skin, adds the contact shadow). Clipped to the image."""
    ox, oy = origin; H, W = rgb.shape[:2]
    x0, y0, x1, y1 = max(SB[0], ox), max(SB[1], oy), min(SB[2], ox + W), min(SB[3], oy + H)
    if x1 <= x0 or y1 <= y0: return 0
    a = rgb[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; f = front[y0:y1, x0:x1]; c = canon[y0:y1, x0:x1]
    ch = ndi.binary_dilation(np.abs(f - c).max(-1) > 0, iterations=1)
    sk = skin(c) & skin(f) & skin(a)
    ratio = np.clip((f + 1) / (c + 1), 0.55, 1.25)
    out = a.copy()
    out[ch & sk] = (a * ratio)[ch & sk]
    out[ch & ~sk] = f[ch & ~sk]
    a[:] = out
    return int(ch.sum())

def process(rgb, alpha, origin, front, canon, kind, rep):
    ox, oy = origin; H, W = alpha.shape
    def alpha_at(c):
        x, y = int(c[0] - ox), int(c[1] - oy)
        return alpha[y, x] if 0 <= x < W and 0 <= y < H else 0
    # neutral-like: holds the canon's own pixels around every piece it shows -> exact transplant
    boxes = [PIECES[k]['box'] for k in (1, 2, 3, 4) if all(alpha_at(c) > 0 for c in PIECES[k].get('balls', [PIECES[k].get('c')]))
             and PIECES[k]['box'][0] >= ox and PIECES[k]['box'][1] >= oy and PIECES[k]['box'][2] <= ox + W and PIECES[k]['box'][3] <= oy + H]
    if boxes and all(is_canon(rgb, origin, canon, b) for b in boxes):
        n = 0
        for b in boxes:
            x0, y0, x1, y1 = b; d = np.abs(front[y0:y1, x0:x1] - canon[y0:y1, x0:x1]).max(-1) > 0
            d &= alpha[y0 - oy:y1 - oy, x0 - ox:x1 - ox] > 0
            rgb[y0 - oy:y1 - oy, x0 - ox:x1 - ox][d] = front[y0:y1, x0:x1][d]; n += int(d.sum())
        rep['mode'] = 'transplant'; rep['px'] = n; return
    rep['mode'] = 'repaint'
    if alpha_at(PIECES[1]['c']) > 0 or alpha_at((838.4, 443.0)) > 0:
        rep['septum_px'] = septum_decal(rgb, origin, front, canon)
    for pid in (3, 4):
        e = PIECES[pid]['balls'][0]
        if alpha_at(e) == 0: continue
        f = find_ball(rgb, alpha, origin, e)
        if f is None: rep['vamp%d' % pid] = 'NOT FOUND'; continue
        B.stud(rgb, (f[0], f[1]), PIECES[pid]['d'], old_r=max(f[2] + 0.4, 2.8), protect_fn=B.lip_protect, origin=origin, **STUD)
        rep['vamp%d' % pid] = [round(float(f[0]), 2), round(float(f[1]), 2), 'moved %.1f px' % f[3]]
    if kind == 'plate' and all(alpha_at(c) > 0 for c in PIECES[2]['balls']):
        pr = find_brow_pair(rgb, alpha, origin, *PIECES[2]['balls'])
        if pr is None: rep['brow'] = 'NOT FOUND'; return
        ft, fb, _ = pr
        bp = B.brow_protect_for(ft[1] + 3.0, fb[1] - 2.8)
        B.stud(rgb, ft[:2], PIECES[2]['d'], old_r=max(ft[2] + 0.4, 3.0), protect_fn=bp, origin=origin, seat=dict(k=0.75, ang=90, half=60), **STUD)
        B.stud(rgb, fb[:2], PIECES[2]['d'], old_r=max(fb[2] + 0.4, 3.0), protect_fn=bp, origin=origin, seat=dict(k=0.75, ang=-90, half=60), **STUD)
        rep['brow'] = [[round(float(ft[0]), 2), round(float(ft[1]), 2)], [round(float(fb[0]), 2), round(float(fb[1]), 2)]]

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--front', default=PD + '/final_proto/front_detailed.png')
    ap.add_argument('--rig', default=RIG); ap.add_argument('--plates', nargs='*'); ap.add_argument('--mouths', nargs='*')
    a = ap.parse_args()
    out = safe_out(a.out + '/x') and a.out
    front = load(a.front); canon = load(CANON)
    rj = json.load(open(a.rig + '/rig.json'))
    jobs = []
    names = a.plates if a.plates is not None else sorted(os.path.basename(p)[:-4] for p in glob.glob(a.rig + '/plates/*.png')
                                                         if not p.endswith('_open.png') and 'eye_region' not in p)
    jobs += [('plate', n, a.rig + '/plates/%s.png' % n, tuple(rj['plate_box'][:2])) for n in names]
    mnames = a.mouths if a.mouths is not None else sorted(os.path.basename(p)[:-4] for p in glob.glob(a.rig + '/mouths/*.png'))
    jobs += [('mouth', n, a.rig + '/mouths/%s.png' % n, tuple(rj['mouth_box'][:2])) for n in mnames]
    report = {}
    for kind, name, src, origin in jobs:
        im = load_rgba(src); rgb = im[..., :3].copy(); alpha = im[..., 3]
        rep = {}
        process(rgb, alpha, origin, front, canon, kind, rep)
        res = np.dstack([np.clip(np.round(rgb), 0, 255), alpha]).astype(np.uint8)
        rep['changed_px'] = int((np.abs(res[..., :3].astype(int) - np.round(im[..., :3]).astype(int)).max(-1) > 0).sum())
        rep['alpha_identical'] = bool((res[..., 3] == im[..., 3].astype(np.uint8)).all())
        if rep['changed_px'] == 0:
            rep['mode'] = 'unchanged (no piece under alpha > 0)'
        else:
            Image.fromarray(res, 'RGBA').save(safe_out('%s/%ss/%s.png' % (out, kind, name)), optimize=True)
        report['%s/%s' % (kind, name)] = rep
        print(kind, name, rep)
    json.dump(report, open(safe_out(out + '/rig_report.json'), 'w'), indent=1)
