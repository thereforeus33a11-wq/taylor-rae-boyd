#!/usr/bin/env python3
"""pierce_front.py - the locked piercing-detail recipe on the LEVELLED front view (v3).

  apply:     python3 pierce_front.py IN.png POS.json OUT.png
  make POS:  python3 pierce_front.py --make-pos BASE.png LEVELLED.png POS.json [--work DIR]

IN       a levelled front (output of v3/tools/level_B.py), e.g. v3/front/1_level.png
POS.json piece positions on that levelled front:
  "src"     a levelled DETAILED front: the unlevelled base with the finished pieces transplanted
            (pd/transplant.py, the recipe's section 4.2), then run through the same level_B.py
            (with --strand-ref BASE). The silver/black ear pieces, the septum and the navel are copied
            from it, inside their boxes only, so they carry exactly the recipe's look and ride the same
            head transform as everything else.
  "decals"  {id: [x0, y0, x1, y1]}  boxes of the copied pieces (1 septum, 5 helix ball, 6 mid-helix hoop,
            7 his-left lobe hoop, 8 his-right rim hoop, 9 his-right lobe hoop, 10 navel skull barbell)
  "studs"   the black beads painted fresh and crisp at 1x (recipe's procedural stud, balls.py):
            vampire bites #3/#4 (d 7.2, old_r 3.0, lip protected) and the brow pair #2 (d 7.0, old_r 3.2,
            brow line protected, seat angle along the tilted bar).
  "find"    true: before painting, each stud is re-found on IN (dark round blob nearest its listed centre,
            window "win" px), so after a mouth change the bites follow the new mouth corners.

Guarantee: pixels outside the decal boxes and the stud boxes are byte-identical to IN (checked, reported).
--make-pos builds src and POS.json from BASE (unlevelled) and LEVELLED (= level_B.py BASE).
"""
import sys, os, json, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/pd'); sys.path.insert(0, HERE)
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

import pd_common as PC
import balls as B
import rig_apply as R
import fixes as FX

STUD = dict(shadow=(0.74, 0.58, 0.60), contact=dict(dx=0.85, dy=1.05, grow=0.4, blur=0.3, k=1.0))
DECAL_IDS = (1, 5, 6, 7, 8, 9, 10)
HALO_IDS = (5, 6, 7, 8, 9)          # pieces over the grey background (recipe: fixes 'halo')
FRONT_DETAILED = PC.PD + '/final_proto/front_detailed.png'


def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


# v3b review fix: the detailed septum ring (#1) read gunmetal, about as dark as the ear hoops; the spec has it
# polished silver, brighter than the hoops. Its metal pixels get a lifting tone curve (the dark outline and the
# pink skin are left alone) and the near-white highlight is widened by about 1 px.
SEPTUM_LIFT = dict(gamma=0.55, lo=(35.0, 30.0), hl=(185.0, 0.6))


def septum_lift(img, box, gamma, lo, hl):
    import cv2
    def sst(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
    x0, y0, x1, y1 = box; s = img[y0:y1, x0:x1].astype(np.float64)
    L = s @ np.array([.299, .587, .114]); sat = s.max(2) - s.min(2)
    w = sst((L - lo[0]) / lo[1]) * (1 - sst((sat - 18) / 16))      # metal only: not the outline, not the skin
    Ln = 255 * (np.clip(L, 0, 255) / 255) ** gamma
    core = np.clip((Ln - hl[0]) / (255 - hl[0]), 0, 1)
    grow = np.clip(cv2.GaussianBlur(core.astype(np.float32), (0, 0), 0.9) * 1.6, 0, 1)
    Ln = np.maximum(Ln, Ln + (250 - Ln) * grow * hl[1] * (Ln > 120))
    k = (Ln / np.maximum(L, 1))[..., None]
    img[y0:y1, x0:x1] = s * (1 - w[..., None]) + np.clip(s * k, 0, 255) * w[..., None]
    return int((w > 0.02).sum())


def save(a, p):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(PC.safe_out(p))


def fwd(x, y):
    """unlevelled base coords -> levelled coords (level_B: rotation + feature/gaze shift); the body below the
    head layer (y > 610: navel) does not move"""
    import level_B as LB
    if y > 610: return float(x), float(y)
    A, _ = LB.rot_mats(LB.P)
    qx, qy = LB.apply_aff(A, np.float64(x), np.float64(y))
    d = LB.feature_field(np.array([qx]), np.array([qy]), LB.P)[0]
    return float(qx + d), float(qy)


def stud_box(c, d):
    m = int(np.ceil(d / 2 + 4)); x0, y0 = int(np.floor(c[0])) - m, int(np.floor(c[1])) - m
    return [x0, y0, x0 + 2 * m + 1, y0 + 2 * m + 1]


def make_pos(base_p, lev_p, pos_p, work):
    os.makedirs(work, exist_ok=True)
    d0 = os.path.join(work, 'detailed_unlevelled.png'); src = os.path.join(work, 'detailed_levelled.png')
    subprocess.run([sys.executable, HERE + '/pd/transplant.py', '--in', base_p, '--out', d0, '--front', FRONT_DETAILED],
                   check=True, stdout=subprocess.DEVNULL)
    rep = json.load(open(os.path.splitext(d0)[0] + '_report.json'))
    subprocess.run([sys.executable, HERE + '/level_B.py', d0, src, '--strand-ref', base_p], check=True, stdout=subprocess.DEVNULL)
    L1, L2 = load(lev_p), load(src)
    diff = np.abs(L2 - L1).max(-1) > 2
    lab, n = ndi.label(ndi.binary_dilation(diff, iterations=2))
    objs = ndi.find_objects(lab)
    decals = {}
    for pid in DECAL_IDS:
        if str(pid) not in rep['done']: continue          # not transplanted (base differs there): left as is
        bx = PC.PIECES[pid]['box']; cs = [fwd(x, y) for x in (bx[0], bx[2]) for y in (bx[1], bx[3])]
        xs = [c[0] for c in cs]; ys = [c[1] for c in cs]
        pb = [int(np.floor(min(xs))) - 2, int(np.floor(min(ys))) - 2, int(np.ceil(max(xs))) + 2, int(np.ceil(max(ys))) + 2]
        # tighten to the changed clusters that overlap the forward-mapped box (+1 px)
        x0 = y0 = 10 ** 6; x1 = y1 = -1
        for i, sl in enumerate(objs):
            ys_, xs_ = sl
            if xs_.stop > pb[0] and xs_.start < pb[2] and ys_.stop > pb[1] and ys_.start < pb[3]:
                x0, y0, x1, y1 = min(x0, xs_.start), min(y0, ys_.start), max(x1, xs_.stop), max(y1, ys_.stop)
        if x1 < 0: continue
        decals[str(pid)] = [max(x0, pb[0]) - 1, max(y0, pb[1]) - 1, min(x1, pb[2]) + 1, min(y1, pb[3]) + 1]
    studs = []
    for pid in (3, 4):
        c = fwd(*PC.PIECES[pid]['balls'][0])
        studs.append(dict(id=pid, c=[round(c[0], 2), round(c[1], 2)], d=7.2, old_r=3.0, protect='lip'))
    (tx, ty), (bx_, by_) = [fwd(*c) for c in PC.PIECES[2]['balls']]
    ang = float(np.degrees(np.arctan2(by_ - ty, bx_ - tx)))      # bar direction, top -> bottom (90 = straight down)
    for c, sa in (((tx, ty), ang), ((bx_, by_), ang - 180)):
        studs.append(dict(id=2, c=[round(c[0], 2), round(c[1], 2)], d=7.0, old_r=3.2, protect=['brow', None, None], seat_ang=round(sa, 2)))
    pos = dict(src=src, decals=decals, studs=studs, find=True, win=[6, 6],
               _note='made by pierce_front.py --make-pos from %s and %s; transplant report: %s' % (base_p, lev_p, rep))
    json.dump(pos, open(PC.safe_out(pos_p), 'w'), indent=1)
    return pos


def apply(in_p, pos_p, out_p):
    pos = json.load(open(pos_p))
    I = load(in_p); img = I.copy(); S = load(pos['src']); ones = np.full(I.shape[:2], 255.0)
    rep = dict(input=in_p, pos=pos_p, decals={}, studs=[])
    allowed = np.zeros(I.shape[:2], bool)
    # stud centres (re-found on IN if asked)
    studs = []
    for s in pos['studs']:
        c = tuple(s['c'])
        if pos.get('find', True) and s['id'] in (3, 4):
            f = R.find_ball(I, ones, (0, 0), c, sx=pos['win'][0], sy=pos['win'][1])
            if f is None: rep['studs'].append(dict(id=s['id'], status='NOT FOUND near %s: skipped' % (c,))); continue
            c = (f[0], f[1])
        studs.append(dict(s, c=list(c)))
    if pos.get('find', True):
        br = [s for s in studs if s['id'] == 2]
        if len(br) == 2:
            f = R.find_brow_pair(I, ones, (0, 0), tuple(br[0]['c']), tuple(br[1]['c']))
            if f is not None:
                br[0]['c'], br[1]['c'] = list(f[0][:2]), list(f[1][:2])
    br = [s for s in studs if s['id'] == 2]
    if len(br) == 2:   # the brow line runs between the two balls: protect the band between them
        y_t, y_b = br[0]['c'][1], br[1]['c'][1]
        for s in br: s['protect'] = ['brow', y_t + 3.0, y_b - 2.8]
    sboxes = [stud_box(s['c'], s['d']) for s in studs]
    # decals: copy the detailed pixels inside each box, never inside a stud box
    smask = np.zeros(I.shape[:2], bool)
    for b in sboxes: smask[b[1]:b[3], b[0]:b[2]] = True
    for pid, (x0, y0, x1, y1) in pos['decals'].items():
        m = (np.abs(S[y0:y1, x0:x1] - I[y0:y1, x0:x1]).max(-1) > 0) & ~smask[y0:y1, x0:x1]
        img[y0:y1, x0:x1][m] = S[y0:y1, x0:x1][m]
        allowed[y0:y1, x0:x1] = True
        rep['decals'][pid] = dict(box=[x0, y0, x1, y1], px=int(m.sum()))
        if int(pid) in HALO_IDS:   # the recipe's "halo" fix: the levelling resample leaves a faint pale rim on the grey
            dm = ndi.binary_dilation(m, iterations=1).astype(float)
            rep['decals'][pid]['halo_px_removed'] = FX.halo_clean(img, [x0, y0, x1, y1], dm)
    if '1' in pos['decals'] and pos.get('septum_lift', True):
        rep['decals']['1']['lift_px'] = septum_lift(img, pos['decals']['1'], **SEPTUM_LIFT)
    for s, b in zip(studs, sboxes):
        pr = s.get('protect', 'lip')
        pf = B.lip_protect if pr == 'lip' else B.brow_protect_for(pr[1], pr[2])
        kw = dict(STUD)
        if 'seat_ang' in s: kw['seat'] = dict(k=0.75, ang=s['seat_ang'], half=60)
        B.stud(img, tuple(s['c']), s['d'], old_c=tuple(s['c']), old_r=s.get('old_r', 3.0), protect_fn=pf, pal=B.BLACK, **kw)
        allowed[b[1]:b[3], b[0]:b[2]] = True
        rep['studs'].append(dict(id=s['id'], c=[round(v, 2) for v in s['c']], box=b, metrics=B.ball_metrics(img, s['c'], s['d'])))
    res = np.clip(np.round(img), 0, 255)
    D = np.abs(res - I).max(-1) > 0
    rep['changed_outside_boxes_before_guard'] = int((D & ~allowed).sum())
    res[~allowed] = I[~allowed]
    rep['changed_px'] = int((np.abs(res - I).max(-1) > 0).sum())
    rep['changed_outside_boxes'] = int(((np.abs(res - I).max(-1) > 0) & ~allowed).sum())
    save(res, out_p)
    json.dump(rep, open(PC.safe_out(os.path.splitext(out_p)[0] + '_report.json'), 'w'), indent=1, default=float)
    return rep, studs


def check_cfg(in_p, out_p, pos, studs, rep, cfg_p):
    """a view config for the recipe's checker (pd/check.py --view CFG OUT): section D"""
    boxes = {k: v for k, v in pos['decals'].items()}
    for s in rep['studs']:
        if 'box' not in s: continue
        k = str(s['id'])
        if k in boxes:
            b = boxes[k]; boxes[k] = [min(b[0], s['box'][0]), min(b[1], s['box'][1]), max(b[2], s['box'][2]), max(b[3], s['box'][3])]
        else: boxes[k] = s['box']
    fx = {1: [], 5: ['halo'], 6: ['smooth', 'halo'], 7: ['smooth', 'halo'], 8: ['smooth', 'halo'], 9: ['smooth', 'halo'], 10: ['warm']}
    cfg = dict(name='front v3 levelled', input=in_p, output=out_p, boxes=boxes,
               pieces=[dict(id=int(k), fixes=fx[int(k)]) for k in pos['decals']],
               studs=[dict(id=s['id'], c=s['c'], d=s['d']) for s in studs])
    json.dump(cfg, open(PC.safe_out(cfg_p), 'w'), indent=1)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--make-pos':
        ap = argparse.ArgumentParser(); ap.add_argument('base'); ap.add_argument('lev'); ap.add_argument('pos')
        ap.add_argument('--work', default='/dev/shm/pierce_front_work')
        a = ap.parse_args(sys.argv[2:])
        print(json.dumps(make_pos(a.base, a.lev, a.pos, a.work), indent=1, default=str))
    else:
        ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('pos'); ap.add_argument('out')
        ap.add_argument('--check-cfg', help='also write a pd/check.py view config here')
        a = ap.parse_args()
        rep, studs = apply(a.inp, a.pos, a.out)
        if a.check_cfg: check_cfg(a.inp, a.out, json.load(open(a.pos)), studs, rep, a.check_cfg)
        print(json.dumps(rep, indent=1, default=float))
