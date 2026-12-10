"""Merge the chest-swell result into options A-D.

M = pixels where the swell differs from the flat canon (any channel).
Inside M: copy the swell pixel where the option still equals the flat canon exactly;
where the option differs from the flat canon (conflict) keep the option pixel and count it.
Writes merged/<ID>/front.png, hisleft.png and merged/MERGE.md. Inputs are read only.
"""
import os, json
import numpy as np
from PIL import Image

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/adult_cues'
SWELL = SCR + '/chest_swell/final'
FLAT = SCR + '/venice_help/turnaround/final'
VIEWS = {'front': 'clothed_front.png', 'hisleft': 'clothed_hisleft.png'}
OUT = BASE + '/merged'


def load(p):
    a = np.array(Image.open(p).convert('RGB'), dtype=np.uint8)
    assert a.shape == (2496, 1664, 3), (p, a.shape)
    return a


def bbox(m):
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def save_png(a, p):
    rp = os.path.realpath(p)
    assert rp.startswith(os.path.realpath(BASE) + '/'), rp
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    Image.fromarray(a, 'RGB').save(rp)  # fresh PNG, no info/metadata passed


def main():
    swell_ok = all(os.path.isfile(os.path.join(SWELL, f)) for f in VIEWS.values())
    report = {'swell_present': swell_ok, 'items': {}}
    for v, fn in VIEWS.items():
        flat = load(os.path.join(FLAT, fn))
        swell = load(os.path.join(SWELL, fn)) if swell_ok else flat
        M = np.any(swell != flat, axis=-1)
        for o in 'ABCD':
            opt = load(os.path.join(BASE, 'options', o, v + '.png'))
            same = np.all(opt == flat, axis=-1)
            copy = M & same
            conf = M & ~same
            out = opt.copy()
            out[copy] = swell[copy]
            save_png(out, os.path.join(OUT, o, v + '.png'))
            # self-check
            chk = load(os.path.join(OUT, o, v + '.png'))
            assert np.array_equal(chk, out)
            assert np.array_equal(chk[~M], opt[~M])
            assert np.array_equal(chk[conf], opt[conf])
            assert np.array_equal(chk[copy], swell[copy])
            report['items'].setdefault(o, {})[v] = {
                'M_pixels': int(M.sum()), 'M_bbox': bbox(M),
                'copied': int(copy.sum()), 'conflicts': int(conf.sum()), 'conflict_bbox': bbox(conf),
            }
            np.save(os.path.join(OUT, o, '_conflict_%s.npy' % v), conf)
    with open(os.path.join(OUT, 'merge.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
