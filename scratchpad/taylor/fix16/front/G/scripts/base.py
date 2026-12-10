"""base.py - re-run F's pipeline in memory (no files written in F) and cache the float results in G/work.
bare0 = F's bare (float), crender = F's clothed render (float), clothed0 = F's clothed (float)."""
import os, sys, time
import numpy as np
FS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/F/scripts'
sys.path.insert(0, FS)
from common import *
import render, clothed
G = os.path.join(FRONT, 'G')
GW = os.path.join(G, 'work')

def main():
    t = time.time()
    B, F = render.field()
    bare0, bi = render.render(V14B, 'bare', B, F)
    print('bare', time.time() - t)
    cr, ci = render.render(V14C, 'clothed', B, F, alt=bare0)
    print('crender', time.time() - t)
    comp, cinfo = clothed.compose(bare0, cr)
    v14c = load(V14C); M = mask()
    c0 = v14c.copy(); c0[M] = comp[M]
    np.savez_compressed(os.path.join(GW, 'base.npz'), bare0=bare0.astype(np.float32), crender=cr.astype(np.float32),
                        clothed0=c0.astype(np.float32), alpha=cinfo['alpha'].astype(np.float32), shadow=cinfo['shadow'].astype(np.float32))
    for nm, a, p in (('bare', bare0, 'bare_v16face.png'), ('clothed', c0, 'clothed_v16face.png')):
        cur = load(os.path.join(BDIR, p))
        d = np.abs(np.clip(np.round(a), 0, 255) - cur).max(-1)
        print(nm, 'diff vs F png: px>0', int((d > 0).sum()), 'max', d.max())
    print('done', time.time() - t)

if __name__ == '__main__':
    main()
