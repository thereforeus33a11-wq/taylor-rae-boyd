import sys, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
v=sys.argv[1]
view=F.load_view(v)
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_tool'
c=F.load_rgb('%s/in/%s_clothed_clean.png'%(R,v)); b=F.load_rgb('%s/in/%s_bare_clean.png'%(R,v))
res=F.apply_view15(view,c,b)
dd=res['dd']; m=res['masks']
dsm=dd['dens_smooth']; dens=dd['dens']; dden=dd['d_den']; Pp=dd['patch']; ps=dd['patch_share']
z=m['zone']
pz=F.polys_mask(z.shape, view.get('patch_zone',[])) if view.get('patch_zone') else np.zeros(z.shape,bool)
sel=(z==F.Z_TAN)&pz&(m['sil_dist']>25)
print(v,'patch zone TAN px (sil>25):',int(sel.sum()))
print(' d_den band : n, mean dens_smooth, mean patch Pp, mean patch_share, mean scatter, mean g_den, drawn dots/50^2 (bare)')
D=res['dots']; kb=res['kept_bare']; fb=D[kb]; fb=fb[fb[:,9]==0]
xi=np.clip(fb[:,0].astype(int),0,z.shape[1]-1); yi=np.clip(fb[:,1].astype(int),0,z.shape[0]-1)
for a,b_ in [(0,2),(2,4),(4,6),(6,9),(9,12),(12,18),(18,30),(30,50),(50,80)]:
    s=sel&(dden>=a)&(dden<b_)
    if s.sum()<100: continue
    nd=int(s[yi,xi].sum())
    print('  %3d-%3d n=%6d  dens_smooth %.1f  Pp %.1f  share %.2f  scatter %.1f  g_den %.2f  drawn/50^2 %.1f'%(a,b_,s.sum(),dsm[s].mean(),Pp[s].mean(),ps[s].mean(),dd['scatter'][s].mean(),dd['g_den'][s].mean(), nd/s.sum()*2500))
np.save('%s/%s_patch_Pp.npy'%(R,v),Pp)
