"""python3 probe.py KIND "x,y;x,y" [STATE=r1fix]: band pass internals per pixel (same arguments as the band stage)"""
import sys, numpy as np, cv2
sys.path.insert(0, '.'); sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/work')
import r1band as RB
import fix_hl as F
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
T = S + '/fix16/outline/tools'
def ld(p): return cv2.imread(p)[:, :, ::-1].astype(np.float32)
k = sys.argv[1]; pts = [tuple(map(int, p.split(','))) for p in sys.argv[2].split(';')]
st = sys.argv[3] if len(sys.argv) > 3 else 'r1fix'
class C: pass
ctx = C()
ctx.img = {kk: ld(f'state/{st}_{kk}.png') for kk in ('bare', 'clothed')}
ctx.base = {kk: ld(f'{S}/fix14/herleft/{kk}_v14.png') for kk in ('bare', 'clothed')}
P = {kk: cv2.imread(f'{T}/masks/protect_herleft_{kk}.png', 0) > 127 for kk in ('bare', 'clothed')}
ctx.prot = lambda kk: P[kk]
ba = F.bandaid_prot(ctx, k)
out, ch, info = RB.run(ctx, k, bandaid=ba, debug=True)
d = info['dbg']; x0, y0, x1, y1 = d['roi']
img = ctx.img[k]
for (x, y) in pts:
    j, i = y - y0, x - x0
    print((x, y), 'in', img[y, x], 'out', out[y, x], 'zone', d['zone'][j, i], 'D', round(float(d['D'][j, i]), 2), 'bw', round(float(d['bw'][j, i]), 2),
          'dom', d['dom'][j, i], 'O', d['O'][j, i], 'skin', d['skin'][j, i], 'hair', d['hair'][j, i])
