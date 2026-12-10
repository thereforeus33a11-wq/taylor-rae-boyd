import sys, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
v='back'; view=F.load_view(v)
c=F.load_rgb('in/back_clothed_clean.png'); b=F.load_rgb('in/back_bare_clean.png')
masks=F.view_masks15(c,b,view)
bands=[(0,3),(3,6),(6,9),(9,12),(12,18),(18,30),(30,50)]
tot=np.zeros(len(bands)); area=None
for so in range(6):
    res=F.apply_view15(view,c,b,masks=masks,seed_offset=so)
    dd=res['dd']; z=masks['zone']; H,W=z.shape
    sel=(z==F.Z_TAN)&(dd['patch_share']>0.9)&(masks['sil_dist']>30)
    D=res['dots'][res['kept_bare']]; D=D[D[:,9]==0]
    xi=np.clip(D[:,0].astype(int),0,W-1); yi=np.clip(D[:,1].astype(int),0,H-1)
    dl=dd['d_den']
    a=[]
    for k,(lo,hi) in enumerate(bands):
        s=sel&(dl>=lo)&(dl<hi); a.append(s.sum())
        tot[k]+=(s[yi,xi]).sum()
    area=np.array(a)
    mp=[dd['dens_smooth'][sel&(dl>=lo)&(dl<hi)].mean() for lo,hi in bands]
print('patch-dominated TAN skin (share>0.9), 6 draws pooled; distance from the shorts tan line:')
for k,(lo,hi) in enumerate(bands):
    print('  %2d-%2d px: map %.1f   drawn %.1f /50^2  (dots %d, area %d px)'%(lo,hi,mp[k],tot[k]/6/area[k]*2500,tot[k],area[k]))
