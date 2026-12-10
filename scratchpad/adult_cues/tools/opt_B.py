"""Option B: option A plus the head layer (hair, face, ears, piercings) scaled to 0.88 as one piece about the
chin/neck join. The background behind the old head is rebuilt, the neck is rejoined under the smaller jaw and
the front strand is re-joined to its unchanged lower part. Soles, body and clothes are option A pixels.
Pixel work only."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, guards, headscale as HS
import opt_A

OUT = C.BASE + '/options/B'
SCALE = 0.88
HEAD_BOX = {'front': (540, 20, 1130, 560), 'hisleft': (540, 20, 1130, 600)}
BOXES = {v: list(opt_A.BOXES[v]) + [HEAD_BOX[v]] for v in ('front', 'hisleft')}


def build(view):
    can = C.load_canon(view)
    a = C.load(C.BASE + '/options/A/%s.png' % view)
    if view == 'front':
        out, log = HS.head_scale_front(a, can, s=SCALE)
    else:
        out, log, _ = HS.head_scale_hisleft(a, can, s=SCALE)
    d = (out != a).any(-1)
    log['changed_vs_A_px'] = int(d.sum())
    log['changed_vs_A_bbox'] = C.bbox(d)
    x0, y0, x1, y1 = HEAD_BOX[view]
    outside = d.copy(); outside[y0:y1, x0:x1] = False
    assert not outside.any(), 'head step changed pixels outside its box: %s' % (C.bbox(outside),)
    return can, out, log


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    report = {}
    for view in ('front', 'hisleft'):
        can, img, log = build(view)
        rep = guards.check(view, img, BOXES[view], diff_path=OUT + '/diff_%s.png' % view, canon_arr=can)
        C.save(img, OUT + '/%s.png' % view)
        report[view] = {'guards': rep, 'log': log}
        print(view, json.dumps(rep), json.dumps({k: log[k] for k in ('changed_vs_A_px', 'changed_vs_A_bbox')}))
    json.dump(report, open(OUT + '/build_log.json', 'w'), indent=1,
              default=lambda o: o.tolist() if hasattr(o, 'tolist') else (list(o) if isinstance(o, tuple) else float(o)))
