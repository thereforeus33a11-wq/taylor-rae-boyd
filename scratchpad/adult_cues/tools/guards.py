"""Guards: abort if a protected pixel changed.

check(view, out, declared_boxes) verifies, against the canon view:
  1. the protected box(es) (open fly / crotch / lower-belly blush) are byte-identical;
  2. every tee-fabric pixel in the chest box is byte-identical (tee = not skin-coloured in the canon,
     with a 1 px margin so anti-aliased skin/tee edge pixels also count as tee);
  3. nothing changed outside the option's declared edit boxes.
It writes a diff mask (white = changed) when diff_path is given, and returns a report dict.
"""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/measure')
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import boxes
import canon as C

PROTECT = {'front': boxes.PROTECT_FRONT, 'hisleft': boxes.PROTECT_HISLEFT}
CHEST = {'front': boxes.CHEST_TEE_FRONT, 'hisleft': boxes.CHEST_TEE_HISLEFT}


def tee_mask(canon_arr, view):
    """Tee-fabric pixels inside the chest box (canon colours): everything not skin, plus a 1 px margin."""
    x0, y0, x1, y1 = CHEST[view]
    skin = C.skinmask(canon_arr)
    tee = ~skin
    tee = C.dilate(tee, 1)
    m = np.zeros(tee.shape, bool)
    m[y0:y1, x0:x1] = tee[y0:y1, x0:x1]
    return m


class GuardError(AssertionError):
    pass


def check(view, out, declared_boxes, diff_path=None, canon_arr=None, strict=True):
    can = C.load_canon(view) if canon_arr is None else canon_arr
    assert out.shape == can.shape == (C.H, C.W, 3) and out.dtype == np.uint8
    diff = (out != can).any(-1)
    rep = {'view': view, 'changed_px': int(diff.sum()), 'changed_bbox': C.bbox(diff)}
    errs = []
    for (x0, y0, x1, y1) in PROTECT[view]:
        n = int(diff[y0:y1, x0:x1].sum())
        rep['protected_changed_px'] = n
        if n:
            errs.append('protected box %s changed: %d px' % ((x0, y0, x1, y1), n))
    tm = tee_mask(can, view)
    n = int((diff & tm).sum())
    rep['chest_tee_px_checked'] = int(tm.sum())
    rep['chest_tee_changed_px'] = n
    if n:
        errs.append('chest tee pixels changed: %d' % n)
    allowed = np.zeros(diff.shape, bool)
    for (x0, y0, x1, y1) in declared_boxes:
        allowed[y0:y1, x0:x1] = True
    n = int((diff & ~allowed).sum())
    rep['outside_declared_px'] = n
    if n:
        errs.append('changes outside declared boxes: %d px, bbox %s' % (n, C.bbox(diff & ~allowed)))
    rep['ok'] = not errs
    rep['errors'] = errs
    if diff_path:
        C.save_any((diff * 255).astype(np.uint8), diff_path)
    if errs and strict:
        raise GuardError('; '.join(errs))
    return rep


if __name__ == '__main__':
    # self-test: the canon against itself must pass with zero difference
    for v in ['front', 'hisleft']:
        a = C.load_canon(v)
        r = check(v, a, [])
        print(json.dumps(r))
