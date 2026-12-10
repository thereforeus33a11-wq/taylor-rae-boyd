import sys, numpy as np
sys.path.insert(0, '.')
import front_fix as FF
from PIL import Image
S = FF.SF.S
s2 = np.asarray(Image.open(S + '/chest_swell/levels/s2/front.png').convert('RGB'))
r2, d2 = FF.shade_report(s2)
print('s2   ', ' '.join(f'{x}:{y}/{v}' for x, (y, v) in r2.items()))
for shade, c0 in [(float(a), float(b)) for a, b in (x.split(',') for x in sys.argv[1:])]:
    o8, info = FF.build(shade, c0=c0)
    r, d = FF.shade_report(o8)
    print(f'sh{shade} c0{c0}', ' '.join(f'{x}:{y}/{v}' for x, (y, v) in r.items()))
    lob = np.mean([r[765][1], r[780][1], r[900][1], r[915][1]]); lob2 = np.mean([r2[765][1], r2[780][1], r2[900][1], r2[915][1]])
    print('   lobes mean %.2f (s2 %.2f, ratio %.2f); centre x840 %.2f (ratio to lobes %.2f); fac %.2f-%.2f' % (lob, lob2, lob / lob2, r[840][1], r[840][1] / lob, info['fac_min'], info['fac_max']))
    # lift check
    for (x, y) in [(770, 725), (842, 725), (915, 725)]:
        print('   lowf delta at (%d,%d): new %.2f  s2 %.2f' % (x, y, d[y, x], d2[y, x]))
