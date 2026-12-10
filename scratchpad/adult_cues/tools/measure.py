"""Proportion measurements for canon, option A and option B (both views), with the same methods as
measure/baseline.py. Writes options/measurements.json and prints a short table."""
import sys, json, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C

SCALE = {'canon': 1.0, 'A': 1.0, 'B': 0.88}
ANCHOR = {'front': (842.0, 507.0), 'hisleft': (840.0, 490.0)}
CHIN_CANON = {'front': 507, 'hisleft': 501}
FACE_W = 210            # front, cheek to cheek (baseline)
NECK_W = 95             # front, at the choker (baseline; unchanged by every option)


def figmask(a, thr=28, x0=400, x1=1300):
    a = a.astype(np.int32)
    bg = np.median(np.concatenate([a[:20].reshape(-1, 3), a[:, :20].reshape(-1, 3)]), axis=0)
    m = np.sqrt(((a - bg) ** 2).sum(-1)) > thr; m[:, :x0] = False; m[:, x1:] = False
    lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n + 1)); return lab == (np.argmax(sz) + 1)


def width(fig, y):
    xs = np.where(fig[int(round(y))])[0]; return int(xs.max() - xs.min() + 1)


def measure(a, view, s):
    fig = figmask(a); soft = figmask(a, thr=15, x0=600, x1=1100)
    crown = int(np.where(soft[:600].any(1))[0].min()); sole = int(np.where(fig.any(1))[0].max())
    ay = ANCHOR[view][1]
    chin = round(ay + s * (CHIN_CANON[view] - ay), 1)
    m = dict(crown=crown, chin=chin, sole=sole, head_px=round(chin - crown, 1),
             heads_tall=round((sole - crown) / (chin - crown), 2))
    if view == 'front':
        mp = lambda y: ay + s * (y - ay)        # canon row -> same feature row in this image
        hair_w = max(width(fig, mp(y)) for y in range(150, 420, 5))
        hair_typ = int(np.median([width(fig, mp(y)) for y in range(230, 340, 5)]))
        shoulder = width(fig, 635)
        m.update(hair_max_w=hair_w, hair_mass_w=hair_typ, shoulder_w=shoulder,
                 hair_mass_to_shoulder=round(hair_typ / shoulder, 2), face_w=round(FACE_W * s, 1),
                 face_to_shoulder=round(FACE_W * s / shoulder, 2), neck_w=NECK_W,
                 neck_to_face=round(NECK_W / (FACE_W * s), 2))
    else:
        m.update(head_depth_max=max(width(fig, ay + s * (y - ay)) for y in range(150, 420, 5)))
    return m


if __name__ == '__main__':
    res = {}
    for view in ('front', 'hisleft'):
        res[view] = {}
        for opt in ('canon', 'A', 'B'):
            a = C.load_canon(view) if opt == 'canon' else C.load(C.BASE + '/options/%s/%s.png' % (opt, view))
            res[view][opt] = measure(a, view, SCALE[opt])
            print(view, opt, json.dumps(res[view][opt]))
    json.dump(res, open(C.BASE + '/options/measurements.json', 'w'), indent=1)
