"""Option C: option B's head-scale approach plus small face cues, all made on the canon-size head before the
single scale step (s = 0.865, so the head on the sheet matches B even with the longer chin).
Face: relaxed mouth (lower lip squashed to 0.75 about the lip line, centre shine repainted, mouth 1.09 wider),
lower face +7 px with the chin point rounded into a flat base, irises 0.89 about their centre with the upper lid
2 px lower over the iris (his left eye's inner corner 3 px in), face blush to 30% of the canon, shoulder and elbow
blush to 70%. Profile: lips pulled back 4 px, the same chin lengthening, upper lid 2 px lower.
Everything else (body/neck cues from A, protected boxes, chest tee) as in B. Pixel work only."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, guards, headscale as HS, headscale_cd as HSCD, blush, facecues as FC
import opt_A, opt_B

ID = 'C'
P = dict(s=0.865, chin=7.0, flat=7.0, jaw=0.0, k=0.89, lid=2.0, corner=3.0, face_frac=0.70, body_frac=0.30,
         lip_back=4.0, squash=0.75, stretch=1.09)
OUT = C.BASE + '/options/' + ID
FACE_BOX = {'front': (700, 378, 960, 460), 'hisleft': (660, 325, 820, 485)}


def blush_boxes(view):
    return [r for r, _ in FC.BODY_BLUSH[view]]


def declared(view, extra=()):
    return list(opt_B.BOXES[view]) + blush_boxes(view) + list(extra)


def face_prep(view, can, a, p, log):
    """Canon-size colour/eye edits on option A's pixels (no geometry change of the head outline)."""
    x0, y0, x1, y1 = FACE_BOX[view]
    fb, _ = blush.reduce(can, view, p['face_frac'])
    a = a.copy(); a[y0:y1, x0:x1] = fb[y0:y1, x0:x1]
    a, binfo = FC.body_blush(a, can, view, p['body_frac'])
    a, nshine = FC.lip_shine_off(a, view)
    eyes = []
    for cfg in FC.EYES[view]:
        lg = {'eye': cfg['name']}
        a = FC.eye_edit(a, cfg, p['k'], p['lid'], corner_dx=p['corner'] if 'corner' in cfg else 0.0, log=lg)
        eyes.append(lg)
    log.update(face_blush_removed=p['face_frac'], body_blush=binfo, lip_shine_px=nshine, eyes=eyes)
    return a


def neck_rim_restore(out, can, box=(896, 512, 921, 546)):
    """Front only. The head-scale background fill (same in B) clips the canon outline and its light rim on the
    right side of the neck, between the choker's bottom corner and the shoulder line (a small notch at about
    x 905, y 534). The body there does not move, so the canon pixels that are not plain background come back."""
    x0, y0, x1, y1 = box
    sub_c = can[y0:y1, x0:x1].astype(int)
    bgc = np.median(can[515:540, 925:945].reshape(-1, 3), axis=0)
    m = np.abs(sub_c - bgc).max(2) > 14
    m &= np.any(out[y0:y1, x0:x1] != can[y0:y1, x0:x1], axis=2)
    res = out.copy()
    res[y0:y1, x0:x1][m] = can[y0:y1, x0:x1][m]
    return res, int(m.sum())


def head_step(view, can, a, p, log):
    if view == 'front':
        F = FC.front_field(p['chin'], p['flat'], p['jaw'], squash=p['squash'], stretch=p['stretch'])
        chin_w = F.fwd(np.array([842.0]), np.array([507.0]))
        anchor = FC.eff_anchor((842.0, float(chin_w[1][0])), (842.0, 507.0), p['s'])
        with FC.HeadWarpHook(HS, F, stamps=FC.STAMPS['front']):
            out, hl = HSCD.head_scale_front(a, can, s=p["s"], anchor=anchor)
        out, nfix = neck_rim_restore(out, can)
        log['neck_rim_px_restored'] = nfix
        log.update(chin_warped_canon_size=round(float(chin_w[1][0]), 2), anchor_eff=[round(v, 2) for v in anchor],
                   chin_on_sheet=507.0, head=hl)
    else:
        F = FC.hisleft_field(p['chin'], p['lip_back'], p['jaw'])
        cw = F.fwd(np.array([794.0]), np.array([493.0]))
        corner_w = (float(cw[0][0]), float(cw[1][0]))
        dst = HS.map_pt((794.0, 493.0), 0.88, (840.0, 490.0))         # where B put the under-jaw corner
        anchor = FC.eff_anchor(corner_w, dst, p['s'])
        chin_w = F.fwd(np.array([728.0]), np.array([505.0]))
        with FC.HeadWarpHook(HS, F, stamps=FC.STAMPS['hisleft']):
            out, hl, dbg = HSCD.head_scale_hisleft(a, can, s=p['s'], anchor=anchor)
        chin_sheet = (anchor[0] + p['s'] * (chin_w[0][0] - anchor[0]), anchor[1] + p['s'] * (chin_w[1][0] - anchor[1]))
        log.update(corner_warped=[round(v, 2) for v in corner_w], corner_on_sheet=[round(v, 2) for v in dst],
                   anchor_eff=[round(v, 2) for v in anchor], chin_on_sheet=[round(float(v), 1) for v in chin_sheet], head=hl)
    return out


def build(view, p=P):
    can = C.load_canon(view)
    a = C.load(C.BASE + '/options/A/%s.png' % view)
    log = {'params': p}
    a = face_prep(view, can, a, p, log)
    out = head_step(view, can, a, p, log)
    return can, out, log


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    report = {}
    for view in ('front', 'hisleft'):
        can, img, log = build(view)
        rep = guards.check(view, img, declared(view), diff_path=OUT + '/diff_%s.png' % view, canon_arr=can)
        C.save(img, OUT + '/%s.png' % view)
        report[view] = {'guards': rep, 'log': log}
        print(view, json.dumps(rep))
    json.dump(report, open(OUT + '/build_log.json', 'w'), indent=1,
              default=lambda o: o.tolist() if hasattr(o, 'tolist') else (list(o) if isinstance(o, tuple) else float(o)))
