import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gcommon import *
import render, jaw2
from jaw2 import *
def rebuild_dbg(out, a, kind):
    info = {}
    c = path_curve(); prof = profiles(); lock = lock_matte(out); lock_px = out[lock].copy()
    out = chin_clean(out, c, info)
    Mi = mirror_right(out, c); S = corner_fill(out, c, info)
    xs = np.arange(out.shape[1]); wS = np.clip((xs - (XM - FEATHER)) / float(FEATHER), 0, 1)[None, :, None]
    o2 = Mi * (1 - wS) + S * wS; o2[:, :801] = Mi[:, :801]
    np.save(os.path.join(GW, 'prestroke_%s.npy' % kind), o2.astype(np.float32))
    np.save(os.path.join(GW, 'prejaw_%s.npy' % kind), out.astype(np.float32))
    return orig(out_in, a, kind) if False else orig_rebuild(out0[0], a, kind)
orig_rebuild = jaw2.rebuild
out0 = [None]
def wrap(out, a, kind):
    out0[0] = out.copy()
    rebuild_dbg(out.copy(), a, kind)
    return orig_rebuild(out, a, kind)
jaw2.rebuild = wrap
B, F = render.field()
img, info = render.render(V14B, 'bare', B, F)
z = np.load(os.path.join(GW, 'base.npz'))
print('same as base:', np.abs(img - z['bare0']).max())
save(np.load(os.path.join(GW, 'prestroke_bare.npy')), os.path.join(GW, 'prestroke_bare.png'))
