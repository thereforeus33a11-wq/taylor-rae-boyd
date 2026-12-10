"""Option D: option C pushed further.
Face (canon size, before the single scale step): lower face +10 px, flat chin base about 22 px, jaw corners pushed
out 5 px, irises 0.85, upper lid 3 px lower, face blush to 15% of the canon, shoulder/elbow blush to 50%.
Head scale 0.81 (chin first placed on the canon chin, y 507). Then the neck lift: head, hair and choker move up
12 px as one rigid piece and the neck below the choker is stretched (harmonic field, shoulders/tee fixed).
Front only: shoulders widened by 12 px per side (harmonic field; tee pixels in the chest box fixed; the upper arm
and sleeve take up the change, everything below y 800 unchanged). Pixel work only."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, guards, harmonic as HM, opt_C

ID = 'D'
P = dict(opt_C.P)
P.update(s=0.81, chin=10.0, flat=11.0, jaw=5.0, k=0.85, lid=3.0, corner=3.0, face_frac=0.85, body_frac=0.50)
LIFT = 12.0
SHOULDER = 12.0
OUT = C.BASE + '/options/' + ID

LIFT_ROI = {'front': (540, 0, 1130, 662), 'hisleft': (560, 0, 1100, 700)}
# body top (2 px above the drawn outline), below which nothing moves; the neck columns stay free down to y 575
FRONT_FIXED_TOP = [(541, 662), (600, 662), (603, 648), (610, 641), (615, 639), (620, 622), (625, 601), (630, 588),
                   (635, 579), (640, 572), (650, 563), (660, 556), (670, 552), (680, 550), (700, 551), (730, 551),
                   (745, 553), (760, 557), (775, 561), (790, 566), (800, 575), (903, 575),
                   (912, 567), (925, 562), (940, 557), (955, 553), (970, 551), (1000, 549),
                   (1010, 551), (1020, 556), (1030, 562), (1040, 573), (1050, 587), (1055, 605), (1060, 620),
                   (1065, 642), (1075, 646), (1082, 662), (1129, 662)]
HISLEFT_FIXED_TOP = [(561, 699), (718, 699), (720, 685), (725, 673), (730, 665), (765, 602), (770, 593), (780, 577),
                     (790, 569), (796, 566), (800, 588), (842, 590), (850, 580), (860, 563), (880, 548), (900, 544),
                     (920, 544), (945, 550), (960, 566), (966, 575), (970, 584), (975, 604), (980, 615), (985, 634),
                     (995, 644), (1099, 699)]


def choker_bottom_src(view, xs):
    """Source row of the last choker row (inclusive), per column; above it everything moves up rigidly."""
    if view == 'front':
        return np.where((xs >= 575) & (xs <= 1095), 536.0, -1e9)
    ms = np.where(xs < 803, 541.0, 541.0 - (xs - 803) * (541.0 - 506.0) / (935.0 - 803.0))
    ms = np.where(xs > 935, 512.0, ms)
    return np.where((xs >= 575) & (xs <= 1085), ms, -1e9)


def lift(img, view, log):
    x0, y0, x1, y1 = LIFT_ROI[view]
    h, w = y1 - y0, x1 - x0
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    ms = choker_bottom_src(view, gx[0])
    moving = gy <= (ms[None, :] - LIFT)
    top = FRONT_FIXED_TOP if view == 'front' else HISLEFT_FIXED_TOP
    poly = top + [(top[-1][0], y1 + 5), (top[0][0], y1 + 5)]
    fixed = HM.poly((np.array(poly) - [x0, y0]).tolist(), (h, w))
    # tee pixels anywhere in the ROI (canon colours, not skin, below the choker) never move
    can = C.load_canon(view)
    ci = can.astype(np.int32)
    tee = (np.abs(ci[..., 0] - ci[..., 2]) < 12) & (C.lum(can) < 70) & C.figmask(can, 18)   # black tee fabric
    tee[:545] = False
    fixed |= C.dilate(tee, 3)[y0:y1, x0:x1]
    fixed |= C.dilate(guards.tee_mask(can, view), 2)[y0:y1, x0:x1]   # every guarded chest-box pixel (incl. bg)
    fixed &= ~moving
    cons = moving | fixed
    val = np.where(moving, -LIFT, 0.0)
    dy = HM.solve(LIFT_ROI[view], cons, val)
    dx = np.zeros_like(dy)
    out, moved = HM.apply(img, LIFT_ROI[view], dx.astype(np.float32), dy.astype(np.float32))
    log['lift'] = dict(px=LIFT, roi=LIFT_ROI[view], moved_px=int(moved.sum()),
                       neck_stretch='choker bottom %s -> %s' % ('536' if view == 'front' else '506-541',
                                                                '524' if view == 'front' else '494-529'))
    return out


SH_ROI = (450, 520, 1250, 820)


def shoulders(img, log):
    x0, y0, x1, y1 = SH_ROI
    h, w = y1 - y0, x1 - x0
    can = C.load_canon('front')
    fig = C.figmask(can, 18)[y0:y1, x0:x1]
    gy, gx = np.mgrid[y0:y1, x0:x1]
    band = (gy >= 575) & (gy <= 690)
    left = fig & (gx < 640) & band
    right = fig & (gx > 1030) & band
    fixed = (gy >= 800) | (gy < 540) | ((gx >= 770) & (gx <= 930) & (gy < 600))
    cx0, cy0, cx1, cy1 = guards.CHEST['front']
    teeb = np.zeros(can.shape[:2], bool)
    teeb[cy0:cy1, cx0:cx1] = (~C.skinmask(can))[cy0:cy1, cx0:cx1]
    fixed |= C.dilate(teeb, 3)[y0:y1, x0:x1]
    # the small tear in the right sleeve straddles the chest-box edge (x 1025-1043, y 665-668): its left half
    # may not move, so the whole tear stays put and the push starts 16 px away from it
    hole = (gx >= 1019) & (gx <= 1049) & (gy >= 659) & (gy <= 674)
    fixed |= hole
    right &= ~C.dilate(hole, 16)
    fixed &= ~(left | right)
    cons = left | right | fixed
    val = np.where(left, -SHOULDER, np.where(right, SHOULDER, 0.0))
    dx = HM.solve(SH_ROI, cons, val)
    dy = np.zeros_like(dx)
    out, moved = HM.apply(img, SH_ROI, dx.astype(np.float32), dy.astype(np.float32))
    log['shoulders'] = dict(px_per_side=SHOULDER, roi=SH_ROI, moved_px=int(moved.sum()))
    return out


def declared(view):
    extra = [LIFT_ROI[view]] + ([SH_ROI] if view == 'front' else [])
    return opt_C.declared(view, extra)


def build(view, p=P):
    can, out, log = opt_C.build(view, p)
    out = lift(out, view, log)
    if view == 'front':
        out = shoulders(out, log)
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
