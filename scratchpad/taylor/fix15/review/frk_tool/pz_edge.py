import numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F, cv2
from PIL import Image
v=sys.argv[1]
view=F.load_view(v)
c=F.load_rgb('in/%s_clothed_clean.png'%v); b=F.load_rgb('in/%s_bare_clean.png'%v)
m=F.view_masks15(c,b,view); dd=F.density15(view,m)
z=m['zone']; pz=F.polys_mask(z.shape, view['patch_zone'])
Pp=dd['patch']; dsm=dd['dens_smooth']
tan=(z==F.Z_TAN)&(m['sil_dist']>20)&(dd['d_den']>20)
din=F.edt(~pz); dout=F.edt(pz)
print(v,'patch_zone polygon:',view['patch_zone'])
for a,b_ in [(0,3),(3,8),(8,15)]:
    si=tan&pz&(din>=a)&(din<b_)
    so=tan&~pz&(dout>=a)&(dout<b_)
    if si.sum()>50 and so.sum()>50:
        print('  inside %d-%d px: Pp %.1f dens_smooth %.1f (n=%d) | outside: Pp %.1f dens_smooth %.1f (n=%d)'%(a,b_,Pp[si].mean(),dsm[si].mean(),si.sum(),Pp[so].mean(),dsm[so].mean(),so.sum()))
# max jump of dens_smooth across the polygon boundary along TAN skin
bd=tan&pz&(din<2)
ys,xs=np.nonzero(bd)
jumps=[]
for y,x in zip(ys[::5],xs[::5]):
    win_in=dsm[max(0,y-6):y+7,max(0,x-6):x+7][ (pz&tan)[max(0,y-6):y+7,max(0,x-6):x+7] ]
    win_out=dsm[max(0,y-6):y+7,max(0,x-6):x+7][ (~pz&tan)[max(0,y-6):y+7,max(0,x-6):x+7] ]
    if len(win_in)>10 and len(win_out)>10:
        jumps.append((win_in.mean()-win_out.mean(), x, y))
jumps.sort()
print('  boundary jump (in-out) of dens_smooth, top 5:', [(round(j,1),x,y) for j,x,y in jumps[-5:]], ' n boundary samples', len(jumps))
