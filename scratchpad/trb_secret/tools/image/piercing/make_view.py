# make_view.py: his piercing recipe, driven by one JSON config per view (tools/views/<view>.json).
#   1. model layer: for each crop group, the model's redraw of the x4 crop (src dir: <tag>_<group>.png, in_<group>.png)
#      is registered back (affine ECC, cached) and each silver piece / helix ball is cut out with a soft mask
#      (seg = jewellery colours, diff = changed vs the input) inside its ROI, colour-matched to the input.
#      per-piece fixes: "warm" (warm black darks: skull sockets), "smooth" (cel flattening of tube texture),
#      "halo" (remove the pale halo over the grey background).
#   2. studs: every black ball (vampire bites, brow balls) is painted procedurally (balls.stud) at its measured centre.
#   3. guard: pixels outside the listed piece boxes are reset to the input; report + diff mask are written.
# usage: python3 make_view.py --cfg views/front.json [--in IMG] [--out OUT.png]
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pd_common import *
import model_layer as ML, fixes as FX, balls as B

STUD = dict(shadow=(0.74, 0.58, 0.60), contact=dict(dx=0.85, dy=1.05, grow=0.4, blur=0.3, k=1.0))

def run(cfg, inp=None, out=None):
    inp = inp or ref_path(cfg['input']); out = safe_out(out or work_path(cfg['output']))
    src = cfg.get('src', SRC_MODEL)
    if not src.startswith('/'): src = PD + '/' + src
    base = load(inp); img = base.copy(); rep = dict(input=inp, cfg=cfg.get('name'), pieces={})
    cache = {}; masks = {}
    for p in cfg.get('pieces', []):
        g = p['g']; x0, y0, x1, y1 = cfg['groups'][g]; key = (g, p['tag'])
        if key not in cache: cache[key] = (ML.model_at(src, cfg, g, p['tag'], ML.S), ML.model_at(src, cfg, g, p['tag'], 1))
        mod8, mod1 = cache[key]
        m = ML.piece_mask(p, cfg, base, mod8, 1)
        mo = ML.colour_fit(base[y0:y1, x0:x1], mod1, m)
        fx = p.get('fixes', [])
        if 'warm' in fx: mo = FX.warm_darks(mo)
        if 'smooth' in fx: mo = FX.cel_smooth(mo, m)
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m[..., None]) + mo * m[..., None]
        masks[p['id']] = (x0, y0, m); rep['pieces'][str(p['id'])] = {}
    for p in cfg.get('pieces', []):
        if 'halo' in p.get('fixes', []):
            x0, y0, m = masks[p['id']]; bx = cfg['boxes'][str(p['id'])]
            rep['pieces'][str(p['id'])]['halo_px_removed'] = FX.halo_clean(img, bx, m[bx[1] - y0:bx[3] - y0, bx[0] - x0:bx[2] - x0])
    for s in cfg.get('studs', []):
        pr = s.get('protect', 'lip')
        if pr == 'lip': pf = B.lip_protect
        elif isinstance(pr, list) and pr[0] == 'brow': pf = B.brow_protect_for(pr[1], pr[2])
        else: pf = None
        kw = dict(STUD)
        if 'seat_ang' in s: kw['seat'] = dict(k=0.75, ang=s['seat_ang'], half=60)
        B.stud(img, tuple(s['c']), s['d'], old_c=tuple(s.get('old_c', s['c'])), old_r=s.get('old_r', 3.0), protect_fn=pf,
               pal=B.BLACK_EAR if s.get('ear') else B.BLACK, **kw)
        rep['pieces'].setdefault(str(s['id']), {})['stud_metrics_%s' % '_'.join(str(round(v)) for v in s['c'])] = \
            B.ball_metrics(img, s['c'], s['d'])
    res = np.clip(np.round(img), 0, 255); b0 = np.round(base)
    D = np.abs(res - b0).max(-1) > 0; inbox = np.zeros(D.shape, bool)
    for pid, bx in cfg['boxes'].items():
        x0, y0, x1, y1 = bx; inbox[y0:y1, x0:x1] = True
        d = D[y0:y1, x0:x1]; ys, xs = np.nonzero(d)
        rep['pieces'].setdefault(pid, {}).update(changed_px=int(d.sum()),
            changed_bbox=[int(xs.min() + x0), int(ys.min() + y0), int(xs.max() + x0), int(ys.max() + y0)] if len(xs) else None)
        if cfg.get('texture_check', True) and pid in [str(p['id']) for p in cfg.get('pieces', []) if 'smooth' in p.get('fixes', []) or p['id'] in (1, 10)]:
            rep['pieces'][pid]['texture'] = dict(before=FX.texture(b0, bx), after=FX.texture(res, bx))
    rep['changed_outside_boxes_before_guard'] = int((D & ~inbox).sum())
    res[~inbox] = b0[~inbox]
    rep['changed_px_total'] = int((np.abs(res - b0).max(-1) > 0).sum())
    save(res, out)
    np.savez_compressed(os.path.splitext(out)[0] + '_diff.npz', diff=np.abs(res - b0).max(-1) > 0)
    json.dump(rep, open(safe_out(os.path.splitext(out)[0] + '_report.json'), 'w'), indent=1, default=float)
    return rep

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cfg', required=True); ap.add_argument('--in', dest='inp'); ap.add_argument('--out')
    a = ap.parse_args()
    cp = a.cfg if os.path.exists(a.cfg) else TOOLS + '/' + a.cfg
    rep = run(json.load(open(cp)), a.inp, a.out)
    print(json.dumps({k: v for k, v in rep.items() if k != 'pieces'}))
    for k, v in rep['pieces'].items(): print(k, {kk: vv for kk, vv in v.items()})
