# check.py: the runnable checklist for his piercing recipe. Prints PASS/FAIL per check, exits 1 on any FAIL.
# usage: python3 check.py [--front FRONT.png] [--rig RIG_OUT_DIR] [--before CANON] [--view CFG.json OUT.png ...]
#   --front:    a canon-aligned front made by make_view.py or transplant.py (default final_proto/front_detailed.png)
#   --rig:      a folder made by rig_apply.py (default final_proto/rig_all); skipped if missing
#   --view:     any other view made by make_view.py from views/<view>.json (repeat the flag per view): section D
#   --no-front: skip section B and the C5 front comparison (when only views or a rig folder are checked)
import sys, os, json, glob, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from pd_common import *
import balls as B, fixes as FX
from rig_apply import blobs
ap = argparse.ArgumentParser(); ap.add_argument('--front', default=PD + '/final_proto/front_detailed.png')
ap.add_argument('--rig', default=PD + '/final_proto/rig_all'); ap.add_argument('--before', default=CANON)
ap.add_argument('--view', nargs=2, action='append', default=[], metavar=('CFG', 'OUT')); ap.add_argument('--no-front', action='store_true')
a = ap.parse_args()
fails = []
def ck(name, ok, info=''):
    print('%s  %s  %s' % ('PASS' if ok else 'FAIL', name, info))
    if not ok: fails.append(name)

def bead_ok(m, strict_halo=True):
    """the shared bead test: glint >= 210 in the upper-left at 9:30-11:30, form, (no halo), contact shadow"""
    return (m['max'] >= 210 and m['max_in_UL'] and 9.5 <= m['glint_clock'] <= 11.5 and m['ul_minus_lr'] >= 12
            and (m['halo'] <= 3 or not strict_halo) and (m['contact'] <= -10 or m['contact_vs_skin'] <= -8))

# ---- A. safety
ck('A1 canon unchanged (md5)', md5(CANON) == CANON_MD5, md5(CANON))
for p in [a.front, a.rig] + [v[1] for v in a.view]:
    ap_ = os.path.abspath(p)
    ck('A2 output outside protected paths: %s' % os.path.basename(p), not any(ap_.startswith(os.path.abspath(q)) for q in PROTECTED))

# ---- B. canon-aligned front
C = load(a.before); F = None
if a.no_front: print('(section B skipped: --no-front)')
else:
    F = load(a.front)
    ck('B1 size 1664x2496', F.shape == C.shape == (2496, 1664, 3), str(F.shape))
    D = np.abs(F - C).max(-1) > 0; inbox = np.zeros(D.shape, bool)
    for pid, p in PIECES.items():
        x0, y0, x1, y1 = p['box']; inbox[y0:y1, x0:x1] = True
        ck('B2 #%d %s changed' % (pid, p['name']), D[y0:y1, x0:x1].sum() > 30, '%d px' % D[y0:y1, x0:x1].sum())
    ck('B3 nothing changed outside the 10 piece boxes', (D & ~inbox).sum() == 0, '%d px outside' % (D & ~inbox).sum())
    ones = np.ones(F.shape[:2])
    diams = {}
    for pid in (2, 3, 4):
        for c in PIECES[pid]['balls']:
            m = B.ball_metrics(F, c, PIECES[pid]['d']); tag = '#%d at %s' % (pid, c)
            ck('B4 %s glint: brightest >= 210 in the upper-left, 9:30-11:30' % tag, m['max'] >= 210 and m['max_in_UL'] and 9.5 <= m['glint_clock'] <= 11.5,
               'max %d at %.1f o\'clock' % (m['max'], m['glint_clock']))
            ck('B5 %s form: upper-left >= 12 brighter than lower-right' % tag, m['ul_minus_lr'] >= 12, str(m['ul_minus_lr']))
            ck('B6 %s no pale halo (<= skin + 3)' % tag, m['halo'] <= 3, str(m['halo']))
            ck('B7 %s contact shadow (lower-right ring >= 10 darker)' % tag, m['contact'] <= -10, str(m['contact']))
            bl = blobs(F, ones, (0, 0), (c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8))
            if bl:
                bb = min(bl, key=lambda t: np.hypot(t[0] - c[0], t[1] - c[1]))
                ck('B8 %s centre within 1 px of the canon' % tag, np.hypot(bb[0] - c[0], bb[1] - c[1]) <= 1.0, '(%.2f, %.2f)' % bb[:2])
            diams[(pid, c)] = m['diam']
    d3, d4 = diams[(3, PIECES[3]['balls'][0])], diams[(4, PIECES[4]['balls'][0])]
    ck('B9 vampire bites the same size (+-0.5 px)', abs(d3 - d4) <= 0.5, '%.2f vs %.2f' % (d3, d4))
    canon_tex = {6: 9.29, 7: 8.62, 8: 13.98, 9: 10.29}
    jl = {}
    for pid in (1, 6, 7, 8, 9, 10):
        x0, y0, x1, y1 = PIECES[pid]['box']; s = F[y0:y1, x0:x1]; L = luma(s); sat = s.max(-1) - s.min(-1)
        ch = D[y0:y1, x0:x1] & (sat < 30)
        ck('B10 #%d tube/metal has a white stripe (>= 220) and a dark core (<= 60)' % pid, L[ch].max() >= 220 and L[ch].min() <= 60,
           'max %d min %d' % (L[ch].max(), L[ch].min()))
        jl[pid] = float(np.median(L[ch & (L < 245)]))
    for pid in (6, 7, 8, 9):
        t = FX.texture(F, PIECES[pid]['box'])
        ck('B11 #%d tube texture <= 1.35 x canon' % pid, t <= 1.35 * canon_tex[pid], '%.2f (canon %.2f)' % (t, canon_tex[pid]))
        img = F.copy(); x0, y0, x1, y1 = PIECES[pid]['box']
        left = FX.halo_clean(img, PIECES[pid]['box'], ndi.binary_dilation(D[y0:y1, x0:x1], iterations=1).astype(float))
        ck('B12 #%d no pale halo over the background (<= 4 halo px left)' % pid, left <= 4, '%d px' % left)
    ck('B13 value order: septum brighter than the ear hoops (median metal luma)', jl[1] > max(jl[6], jl[7], jl[8], jl[9]),
       'septum %.0f, hoops %s' % (jl[1], [round(jl[k]) for k in (6, 7, 8, 9)]))
    ck('B14 #7 and #9 match (median metal luma within 25)', abs(jl[7] - jl[9]) <= 25, '%.0f vs %.0f' % (jl[7], jl[9]))
    for cx, cy in ((828, 979), (847, 979)):
        s = F[cy - 4:cy + 5, cx - 4:cx + 5].reshape(-1, 3); o = np.argsort(luma(s)); dk = s[o[:10]].mean(0)
        ck('B15 skull socket at (%d,%d) is warm near-black (R >= G, R >= B, <= 30)' % (cx, cy), dk[0] >= dk[1] and dk[0] >= dk[2] and dk.max() <= 30,
           str(np.round(dk, 1).tolist()))

# ---- C. rig
if os.path.isdir(a.rig):
    rep = json.load(open(a.rig + '/rig_report.json'))
    rj = json.load(open(RIG + '/rig.json'))
    for key, r in rep.items():
        kind, name = key.split('/')
        if r.get('changed_px', 0) == 0: continue
        src = load_rgba('%s/%ss/%s.png' % (RIG, kind, name)); dst = load_rgba('%s/%ss/%s.png' % (a.rig, kind, name))
        ck('C1 %s alpha untouched' % key, (src[..., 3] == dst[..., 3]).all())
        org = tuple(rj['plate_box'][:2] if kind == 'plate' else rj['mouth_box'][:2])
        cs = []
        if r.get('mode') == 'transplant':
            cs = [(pid, c) for pid in (2, 3, 4) for c in PIECES[pid]['balls']]
        else:
            for pid in (3, 4):
                v = r.get('vamp%d' % pid)
                if isinstance(v, list): cs.append((pid, tuple(v[:2])))
                elif v is not None: ck('C2 %s vampire bite #%d found' % (key, pid), False, str(v))
            if isinstance(r.get('brow'), list): cs += [(2, tuple(c)) for c in r['brow']]
            elif r.get('brow') is not None: ck('C2 %s brow pair found' % key, False, str(r['brow']))
        for pid, c in cs:
            m = B.ball_metrics(dst[..., :3], c, PIECES[pid]['d'], origin=org)
            # contact: lower-right ring darker than the upper-left ring OR than the local skin (a brow or lip line
            # next to the upper-left ring makes the first measure weak on some expressions)
            ok = m['max'] >= 210 and m['max_in_UL'] and m['ul_minus_lr'] >= 12 and (m['contact'] <= -10 or m['contact_vs_skin'] <= -8)
            ck('C3 %s #%d at (%.1f,%.1f) glossy bead (glint UL, form, contact)' % (key, pid, c[0], c[1]), ok,
               'max %d %.1f o\'clock ul-lr %.0f contact %.0f / vs skin %.0f' % (m['max'], m['glint_clock'], m['ul_minus_lr'], m['contact'], m['contact_vs_skin']))
    nf = os.path.join(os.path.dirname(a.rig.rstrip('/')), 'rig_plate_detailed.png')
    if os.path.exists(nf):
        ck('C4 rig_plate_detailed.png == processed neutral plate', (load_rgba(nf) == load_rgba(a.rig + '/plates/neutral.png')).all())
        if F is not None:
            P0 = load_rgba(RIG + '/plates/neutral.png'); P1 = load_rgba(nf); ox, oy = rj['plate_box'][:2]
            fr = F[oy:oy + 288, ox:ox + 256]; ch = np.abs(P1[..., :3] - P0[..., :3]).max(-1) > 0
            ck('C5 neutral plate pieces are pixel-identical to the front', (np.abs(P1[..., :3] - fr)[ch].max() if ch.any() else 0) == 0)

# ---- D. other views (make_view.py + views/<view>.json)
for cfgp, outp in a.view:
    cfg = json.load(open(cfgp if os.path.exists(cfgp) else TOOLS + '/' + cfgp)); vn = os.path.basename(cfgp)
    I = load(ref_path(cfg['input'])); O = load(outp)
    ck('D1 %s same size as its input' % vn, I.shape == O.shape, str(O.shape))
    if I.shape != O.shape: continue
    D = np.abs(O - I).max(-1) > 0; inbox = np.zeros(D.shape, bool)
    for pid, bx in cfg['boxes'].items():
        x0, y0, x1, y1 = bx; inbox[y0:y1, x0:x1] = True
        ck('D2 %s #%s changed' % (vn, pid), D[y0:y1, x0:x1].sum() > 30, '%d px' % D[y0:y1, x0:x1].sum())
    ck('D3 %s nothing changed outside its piece boxes' % vn, (D & ~inbox).sum() == 0, '%d px outside' % (D & ~inbox).sum())
    for s in cfg.get('studs', []):
        m = B.ball_metrics(O, tuple(s['c']), s['d'])
        ck('D4 %s #%d bead at %s (glint UL 9:30-11:30, form, no halo, contact)' % (vn, s['id'], s['c']), bead_ok(m),
           'max %d %.1f o\'clock ul-lr %.0f halo %.0f contact %.0f / vs skin %.0f' % (m['max'], m['glint_clock'], m['ul_minus_lr'], m['halo'], m['contact'], m['contact_vs_skin']))
    for p in cfg.get('pieces', []):
        bx = cfg['boxes'][str(p['id'])]; x0, y0, x1, y1 = bx; fx = p.get('fixes', [])
        s = O[y0:y1, x0:x1]; L = luma(s); ch = D[y0:y1, x0:x1] & ((s.max(-1) - s.min(-1)) < 30)
        if ch.sum() > 10:
            ck('D5 %s #%d metal has a white stripe (>= 220) and a dark core (<= 60)' % (vn, p['id']), L[ch].max() >= 220 and L[ch].min() <= 60,
               'max %d min %d' % (L[ch].max(), L[ch].min()))
        if 'smooth' in fx:
            t0, t1 = FX.texture(I, bx), FX.texture(O, bx)
            # a flat input has a tiny baseline, so the limit is never below 13.5 (the finished front's hoops: 9.2-13.2)
            lim = max(1.35 * t0 + 0.5, 13.5)
            ck('D6 %s #%d tube texture <= max(1.35 x input, 13.5)' % (vn, p['id']), t1 <= lim, '%.2f (input %.2f, limit %.1f)' % (t1, t0, lim))
        if 'halo' in fx:
            left = FX.halo_clean(O.copy(), bx, ndi.binary_dilation(D[y0:y1, x0:x1], iterations=1).astype(float))
            ck('D7 %s #%d no pale halo over the background (<= 4 px left)' % (vn, p['id']), left <= 4, '%d px' % left)
        if 'warm' in fx:
            dk = s.reshape(-1, 3)[np.argsort(L.ravel())[:20]].mean(0)
            ck('D8 %s #%d darkest metal is warm black, not teal (R >= G, R >= B)' % (vn, p['id']), dk[0] >= dk[1] and dk[0] >= dk[2],
               str(np.round(dk, 1).tolist()))
print('\n%d FAIL' % len(fails) if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
