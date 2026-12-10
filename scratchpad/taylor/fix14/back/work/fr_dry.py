import sys, os, json
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
sys.path.insert(0,FR); sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
import freckles14 as F, numpy as np
from common14 import ST
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/work/fr'
view=F.load_view('back')
c=F.load_rgb(f'{ST}/C_s22c.png'); b=F.load_rgb(f'{ST}/B_s22c.png')
res=F.apply_view(view,c,b,erase=True,maps_dir=os.path.join(FR,'maps'))
acc=F.acceptance(view,res,c,b)
bad=[x for x in acc if not x['ok']]
print('acceptance:',len(acc),'checks,',len(bad),'failed')
for x in bad: print('  FAIL',x)
for k in ('clothed','bare','clean_clothed','clean_bare'): F.save_rgb(res[k],f'{W}/{k}.png')
for k in res:
    if k.startswith('removed'): np.save(f'{W}/{k}.npy',np.asarray(res[k]))
print('summary',res['summary'])
