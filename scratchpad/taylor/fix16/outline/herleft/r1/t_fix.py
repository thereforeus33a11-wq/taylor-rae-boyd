"""python3 t_fix.py STATE fn1,fn2 [kinds] -> look/tf_{k}.png  (applies fix_r1 functions to state/STATE_{k}.png)"""
import sys, numpy as np, cv2
sys.path.insert(0, '.')
import fix_r1 as FX
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
T = S + '/fix16/outline/tools'
def ld(p): return cv2.imread(p)[:, :, ::-1].astype(np.float32)
class Ctx: pass
ctx = Ctx()
kinds = sys.argv[3].split(',') if len(sys.argv) > 3 else ['bare', 'clothed']
ctx.img = {k: ld(f'state/{sys.argv[1]}_{k}.png') for k in ('bare', 'clothed')}
ctx.base = {k: ld(f'{S}/fix14/herleft/{k}_v14.png') for k in ('bare', 'clothed')}
P = {k: cv2.imread(f'{T}/masks/protect_herleft_{k}.png', 0) > 127 for k in ('bare', 'clothed')}
ctx.prot = lambda k: P[k]
for k in kinds:
    for fn in sys.argv[2].split(','):
        ctx.img[k] = np.asarray(getattr(FX, fn)(ctx, k), np.float32)
    cv2.imwrite(f'look/tf_{k}.png', np.clip(np.rint(ctx.img[k]), 0, 255).astype(np.uint8)[:, :, ::-1])
    print(k, 'done')
