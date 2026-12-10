import sys, numpy as np, cv2
sys.path.insert(0, '.')
from restroke import restroke
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
def ld(p): return cv2.imread(p)[:, :, ::-1].astype(np.float32)
guide = [(861.0,893),(861.7,909),(862.6,925),(864.1,941),(865.3,957),(866.1,973),(866.2,989),(866.2,1005),(866.1,1021),(865.9,1037),(865.4,1053),(864.7,1069),(863.2,1085),(861.1,1101),(858.6,1117),(854.0,1133),(847.3,1149),(840.3,1165)]
for k in ("bare", "clothed"):
    cur = ld(f'state/clean_{k}.png'); src = ld(f'{S}/fix14/herleft/{k}_v14.png')
    g = guide if k == "bare" else guide[:13]
    out, chg, dbg = restroke(cur, src, g, R=6, width=3.4, smooth=10, debug=True)
    print(k, chg.sum(), np.round(dbg['w'][::8], 1))
    cv2.imwrite(f'look/t_rs_{k}.png', np.clip(np.rint(out), 0, 255).astype(np.uint8)[:, :, ::-1])
