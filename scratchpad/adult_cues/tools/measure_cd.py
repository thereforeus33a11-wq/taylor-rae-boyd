"""Proportion and blush measurements for canon, A, B, C and D (both views), with the methods of measure.py.
Each option's head is a scale about an effective anchor (plus a 12 px lift in D), so a canon row y lands at
ay + s * (y - ay) - lift. The chin is the canon chin pushed down by the option's lower-face warp first.
Writes options/measurements_CD.json and prints a short table."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, facecues as FC
from measure import figmask, width, FACE_W, NECK_W, CHIN_CANON

OPTS = ('canon', 'A', 'B', 'C', 'D')


def geom(opt, view):
    """(scale, anchor_y, anchor_x, lift, chin_on_sheet, face_warp_field or None)."""
    if opt in ('canon', 'A'):
        return 1.0, 0.0, 0.0, 0, float(CHIN_CANON[view]), None
    if opt == 'B':
        ax, ay = (842.0, 507.0) if view == 'front' else (840.0, 490.0)
        return 0.88, ay, ax, 0, ay + 0.88 * (CHIN_CANON[view] - ay), None
    lg = json.load(open(C.BASE + '/options/%s/build_log.json' % opt))[view]['log']
    p = lg['params']; s = p['s']; ax, ay = lg['anchor_eff']
    lift = 12 if opt == 'D' else 0
    if view == 'front':
        F = FC.front_field(p['chin'], p['flat'], p['jaw'], squash=p['squash'], stretch=p['stretch'])
        cx, cy = 842.0, float(CHIN_CANON[view])
    else:
        F = FC.hisleft_field(p['chin'], p['lip_back'], p['jaw'])
        cx, cy = 728.0, float(CHIN_CANON[view])
    wy = float(F.fwd(np.array([cx]), np.array([cy]))[1][0])
    return s, ay, ax, lift, ay + s * (wy - ay) - lift, F


def redness(a, box, fig):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    sub = a[y0:y1, x0:x1].astype(np.int32); m = fig[y0:y1, x0:x1]
    rg = (sub[..., 0] - sub[..., 1])[m & (sub.mean(2) > 150)]
    base = np.percentile(rg, 15)
    return float(np.clip(rg - base, 0, None).mean())


def measure(a, view, opt):
    s, ay, ax, lift, chin, _ = geom(opt, view)
    fig = figmask(a); soft = figmask(a, thr=15, x0=600, x1=1100)
    crown = int(np.where(soft[:600].any(1))[0].min()); sole = int(np.where(fig.any(1))[0].max())
    mp = lambda y: ay + s * (y - ay) - lift
    mpx = lambda x: ax + s * (x - ax)
    m = dict(crown=crown, chin=round(chin, 1), sole=sole, head_px=round(chin - crown, 1),
             heads_tall=round((sole - crown) / (chin - crown), 2))
    if view == 'front':
        hair_w = max(width(fig, mp(y)) for y in range(150, 420, 5))
        hair_typ = int(np.median([width(fig, mp(y)) for y in range(230, 340, 5)]))
        shoulder = width(fig, 635)
        m.update(hair_max_w=hair_w, hair_mass_w=hair_typ, shoulder_w=shoulder,
                 hair_mass_to_shoulder=round(hair_typ / shoulder, 2), face_w=round(FACE_W * s, 1),
                 face_to_shoulder=round(FACE_W * s / shoulder, 2), neck_w=NECK_W,
                 neck_to_face=round(NECK_W / (FACE_W * s), 2))
        fb = (mpx(700), mp(378), mpx(960), mp(445))
        m['face_blush'] = round(redness(a, fb, fig), 2)
        m['shoulder_blush'] = round(np.mean([redness(a, b, fig) for b in [(612, 560, 730, 652), (945, 560, 1070, 652)]]), 2)
        m['elbow_blush'] = round(np.mean([redness(a, b, fig) for b in [(460, 810, 612, 988), (1065, 820, 1216, 982)]]), 2)
    else:
        m.update(head_depth_max=max(width(fig, mp(y)) for y in range(150, 420, 5)))
        fb = (mpx(660), mp(325), mpx(820), mp(440))
        m['face_blush'] = round(redness(a, fb, fig), 2)
        m['shoulder_blush'] = round(redness(a, (825, 545, 972, 667), fig), 2)
        m['elbow_blush'] = round(redness(a, (853, 842, 970, 1050), fig), 2)
    return m


if __name__ == '__main__':
    res = {}
    for view in ('front', 'hisleft'):
        res[view] = {}
        for opt in OPTS:
            a = C.load_canon(view) if opt == 'canon' else C.load(C.BASE + '/options/%s/%s.png' % (opt, view))
            res[view][opt] = measure(a, view, opt)
        cb = res[view]['canon']
        for opt in OPTS:
            r = res[view][opt]
            for k in ('face_blush', 'shoulder_blush', 'elbow_blush'):
                r[k + '_vs_canon'] = round(r[k] / cb[k], 2) if cb[k] else None
            print(view, opt, json.dumps(r))
    json.dump(res, open(C.BASE + '/options/measurements_CD.json', 'w'), indent=1)
