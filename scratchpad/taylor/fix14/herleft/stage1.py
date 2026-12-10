"""v14 stage 1: tan layers. Kc1 (clothed skin) and Kb1 (bare skin) from the v13 tan layers, with the far-leg
fix, the bare feet rebuilt from the clothed feet, and the local repairs."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
import farleg, feet14, fixes14 as fx
import pickle
os=__import__('os'); os.chdir(F14)
Kc=load(F13+'w/Kc_tan.png'); Kb=load(F13+'w/Kb_tan.png')
Kc1=farleg.apply(Kc)
# shared repairs (pixels identical in both layers below the hand)
fing=fx.box(822,1170,958,1306)
Kc1,n=fx.reink(Kc1,fing&(fx.yy<1288)|fing&(fx.xx<935)); print('reink fingers clothed',n)
Kc1=fx.fold(Kc1); Kc1=fx.notch(Kc1)
Kc1,n=fx.bandaid_halo(Kc1); print('bandaid halo px',n)
Kc1,n=fx.nostril(Kc1); print('nostril px clothed',n)
Kc1,n,col=fx.underbust(Kc1); print('underbust dash px',n,col)
# fingers: black crisp outlines (the part below the glove is visible in both images)
Kc1=fx.deblock(Kc1,fx.box(700,1130,960,1350))
# ---- bare: rows from 1360 down = clothed skin with the feet rebuilt ----
T,mm=feet14.run(Kc1)
pickle.dump(mm,open('w/feet_masks.pkl','wb'))
Kb1=Kb.copy()
Kb1[1360:]=T[1360:]
# bare-only rows above 1360 get the same repairs
hand=fx.box(822,1088,958,1306)
Kb1,n=fx.reink(Kb1,hand&(fx.yy<1288)|hand&(fx.xx<935)); print('reink hand bare',n)
kn=fx.box(860,1180,945,1245)&(skinness(Kb1)>0.5)
Kb1=fx.sharpen(Kb1,kn,amount=0.55,sigma=2.5,clamp=2)
Kb1=fx.fold(Kb1)
Kb1,n=fx.nostril(Kb1); print('nostril px bare',n)
Kb1,n,col=fx.underbust(Kb1); print('underbust dash px bare',n)
Kb1=fx.shoulder_rim(Kb1)
Kb1,n=fx.hand_halo(Kb1); print('hand halo px',n)
Kb1=fx.deblock(Kb1,fx.box(700,1090,1040,1360))
# bangs: hair only (the eyebrow and eye stay as v13, DECISIONS F); halo-free sharpen (DECISIONS D)
bangs=fx.box(696,108,842,268)&~fx.box(720,234,806,268)
Kb1,n=fx.reink(Kb1,bangs,gain=1.25,thr=14,core_max=70,min_area=30); print('reink bangs',n)
Kb1=fx.sharpen(Kb1,bangs&(lum(Kb1)>60),amount=1.1,sigma=1.1,clamp=1)
save(Kc1,'w/Kc1.png'); save(Kb1,'w/Kb1.png')
print('stage1 ok')
