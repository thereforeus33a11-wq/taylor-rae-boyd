import sys, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
from PIL import Image
L=lambda p: np.asarray(Image.open(p).convert('RGB'))
view=F.load_view('front')
for nm,cp,bp in [('clean','in/front_clothed_clean.png','in/front_bare_clean.png'),('soft repaint MED~0.45','rp2/front_clothed_rp.png','rp2/front_bare_rp.png')]:
    c=L(cp); b=L(bp); m=F.view_masks15(c,b,view); dd=F.density15(view,m)
    z=m['zone']; vis=F.freckle_visible(m)
    tanv=(z==F.Z_TAN)&vis&(m['sil_dist']>25)&(dd['patch_share']<0.5)
    dl=dd['d_tee']; Wt=dd['W_tee']
    on=(np.abs(dl)<3)&tanv
    Wv=np.median(Wt[on])
    print(nm,'line px',int(on.sum()),'median W used by the check: %.1f'%Wv,' share of line px with W<40: %.2f'%(Wt[on]<40).mean())
    dsm=dd['dens_smooth']; fe=dd['F_tee']; ft=dd['F_tan']*dd['g_den']
    for lab,sel in [('W<40 lines (sleeve/neck)',Wt<40),('W>=40 lines (crop hem)',Wt>=40)]:
        for Wc in (25.0,80.0):
            half=tanv&sel&(np.abs(dl-Wc/2)<2)
            if half.sum()>100:
                num=(dsm-fe*dd['g_den'])[half].sum(); den=(ft-fe*dd['g_den'])[half].sum()
                print('   %s at d=W/2 with W=%.0f: g=%.2f (n=%d)'%(lab,Wc,num/den,half.sum()))
