"""Neck lift for options F and G: option D's harmonic lift (read-only copy of opt_D.lift) with LIFT as a parameter,
and the displacement field returned so the guards can find the rows that match base rows.
Head, hair and choker move up `px` as one rigid piece; the neck below the choker stretches; the body outline,
shoulders and every tee pixel are fixed (D's FRONT/HISLEFT_FIXED_TOP lines). Nothing below y 662 / 700 moves."""
import numpy as np
import base  # noqa: F401  (canon -> soft-chest base)
import canon as C, guards, harmonic as HM, opt_D


def lift(img, view, px, log=None):
    x0, y0, x1, y1 = opt_D.LIFT_ROI[view]
    h, w = y1 - y0, x1 - x0
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    ms = opt_D.choker_bottom_src(view, gx[0])
    moving = gy <= (ms[None, :] - px)
    top = opt_D.FRONT_FIXED_TOP if view == 'front' else opt_D.HISLEFT_FIXED_TOP
    poly = top + [(top[-1][0], y1 + 5), (top[0][0], y1 + 5)]
    fixed = HM.poly((np.array(poly) - [x0, y0]).tolist(), (h, w))
    can = C.load_canon(view)
    ci = can.astype(np.int32)
    tee = (np.abs(ci[..., 0] - ci[..., 2]) < 12) & (C.lum(can) < 70) & C.figmask(can, 18)
    tee[:545] = False
    fixed |= C.dilate(tee, 3)[y0:y1, x0:x1]
    fixed |= C.dilate(guards.tee_mask(can, view), 2)[y0:y1, x0:x1]
    fixed &= ~moving
    cons = moving | fixed
    val = np.where(moving, -float(px), 0.0)
    dy = HM.solve(opt_D.LIFT_ROI[view], cons, val)
    dx = np.zeros_like(dy)
    out, moved = HM.apply(img, opt_D.LIFT_ROI[view], dx.astype(np.float32), dy.astype(np.float32))
    if log is not None:
        log['lift'] = dict(px=px, roi=opt_D.LIFT_ROI[view], moved_px=int(moved.sum()))
    return out, dy


def src_row(dy, view, x, y_src):
    """Output row (float) whose content comes from base row y_src in column x (out(y) = in(y - dy(y)))."""
    x0, y0, x1, y1 = opt_D.LIFT_ROI[view]
    col = dy[:, x - x0]
    ys = np.arange(y0, y1) - col                      # source row for each output row
    return float(np.interp(y_src, ys, np.arange(y0, y1)))
