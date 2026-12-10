"""patches.py - G's replacement for jaw2.rebuild: F's steps, plus rcorner.build before the stroke."""
import numpy as np
from gcommon import *
import jaw2
from jaw2 import path_curve, profiles, lock_matte, chin_clean, mirror_right, corner_fill, render_stroke, XM, FEATHER
import rcorner

RCORNER = True


def rebuild_g(out, a, kind):
    info = {}
    c = path_curve()
    prof = profiles()
    lock = lock_matte(out)
    lock_px = out[lock].copy()
    out = chin_clean(out, c, info)
    Mi = mirror_right(out, c)
    S = corner_fill(out, c, info)
    xs = np.arange(out.shape[1])
    wS = np.clip((xs - (XM - FEATHER)) / float(FEATHER), 0, 1)[None, :, None]
    out = Mi * (1 - wS) + S * wS
    out[:, :801] = Mi[:, :801]
    if RCORNER:
        ri = {}
        out = rcorner.build(out, c, ri)
        info['rcorner'] = ri
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    Ltot = seg[-1]
    BLEND = 46.0

    def w_cheek(s):
        w = np.clip((s - (Ltot - BLEND)) / BLEND, 0, 1)
        return w * w * (3 - 2 * w)

    def alpha(s):
        return np.clip(s / 4.0, 0, 1) * np.clip((Ltot - s) / 6.0, 0, 1)

    out, A = render_stroke(out, c, prof, (700, 300, 900, 416), w_cheek, alpha)
    out[lock] = lock_px
    info['path_len'] = round(float(Ltot), 1)
    info['lock_px'] = int(lock.sum())
    return out, info


def install():
    jaw2.rebuild = rebuild_g
