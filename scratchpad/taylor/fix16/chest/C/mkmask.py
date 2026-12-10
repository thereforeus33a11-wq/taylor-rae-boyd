"""Write the changed-pixel masks (white = differs from v14): mask.png is the union of bare and clothed."""
import os
import numpy as np
from PIL import Image
from geomC import *

M = allowed()
out = {}
for kind in ('bare', 'clothed'):
    d = np.abs(load(os.path.join(HERE, '%s_v16chest.png' % kind)) - v14(kind)).max(2) > 0
    out[kind] = d
    Image.fromarray((d * 255).astype(np.uint8)).save(os.path.join(HERE, 'mask_%s.png' % kind))
    ys, xs = np.nonzero(d)
    print(kind, 'changed', int(d.sum()), 'outside allowed', int((d & ~M).sum()),
          'bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
u = out['bare'] | out['clothed']
Image.fromarray((u * 255).astype(np.uint8)).save(os.path.join(HERE, 'mask.png'))
print('union changed', int(u.sum()), 'outside allowed', int((u & ~M).sum()), 'allowed px', int(M.sum()))
