"""Build the finished soft-chest set into chest_swell/final/. Deterministic; no image model.
  front    : front_fix.build()  (s2 + reviewer fixes 2 and 3)
  hisleft  : solve_hisleft.solve()  (s2 geometry + tuck, fix 1)
  hisright : solve_hisright.solve(hisleft)  (same method mirrored, matched to his left, fix 5)
  back     : byte copy of the canon (no change needed; see MEASURE.md)
The canon files in venice_help/turnaround/final/ are only read."""
import sys, os, shutil, hashlib, json, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import front_fix as FF, solve_hisleft as SL, solve_hisright as SR, side_build as SB
S = SB.S
OUT = S + '/chest_swell/final/'
os.makedirs(OUT, exist_ok=True)
fr, finfo = FF.build()
Image.fromarray(fr).save(OUT + 'clothed_front.png')
hl, D_l, D0_l, T_l, _ = SL.solve(verbose=False)
Image.fromarray(hl).save(OUT + 'clothed_hisleft.png')
hr, D_r, D0_r, T_r, _ = SR.solve(OUT + 'clothed_hisleft.png', verbose=False)
Image.fromarray(hr).save(OUT + 'clothed_hisright.png')
shutil.copyfile(SB.CAN + 'clothed_back.png', OUT + 'clothed_back.png')
np.savez(OUT + '../fix/push_profiles.npz', D_l=D_l, D0_l=D0_l, D_r=D_r, D0_r=D0_r,
         ys_l=SB.ys_of('hisleft'), ys_r=SB.ys_of('hisright'))
json.dump(dict(front=finfo, front_params=dict(p=FF.S2['p'], g=FF.S2['g'], lift=FF.S2['lift'], lam=FF.S2['lam'], shade=FF.SHADE,
               centre_fill=0.55, line_u=FF.U_N, line_y=FF.Y_N, side_easing='removed'),
               hisleft=dict(w=SL.W_S2, max_push=float(D_l.max())), hisright=dict(w=SL.W_S2, max_push=float(D_r.max()))),
          open(OUT + '../fix/build_params.json', 'w'), indent=1)
for v in ('front', 'hisleft', 'hisright', 'back'):
    p = OUT + 'clothed_%s.png' % v; im = Image.open(p)
    print(v, im.size, im.mode, hashlib.md5(open(p, 'rb').read()).hexdigest())
