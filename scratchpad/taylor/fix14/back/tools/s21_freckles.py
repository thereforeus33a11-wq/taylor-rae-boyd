# s21: freckles with the shared tool (fix14/freckles), applied last. Erases the old v13 body freckles inside the
# view's erase polygons, then renders the same calibrated field onto clothed and bare.
import sys, os, json
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
import freckles14 as F
from common14 import ST
src=sys.argv[1]; dst=sys.argv[2]
# local copy of the CURRENT shared back map, plus two v14-back-specific keys the tool documents:
#  erase_protect = the buttock erase polygon (v13 buttock freckles were already removed in the v14 repaint; a second
#                  erase only nibbles line tips and tan-line corners), exclude_visible = the thin gluteal-fold tails.
VJ='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/work/back_view14.json'
v=json.load(open(os.path.join(F.HERE,'maps','back.json')))
butt=[p for p in v['erase'] if min(q[1] for q in p)>=900]
v['erase_protect']=list(v.get('erase_protect',[]))+butt
v['exclude_visible']=list(v.get('exclude_visible',[]))+[[[650,1228],[674,1228],[674,1244],[650,1244]],[[958,1238],[990,1238],[990,1258],[958,1258]]]
json.dump(v,open(VJ,'w'),indent=1)
print('buttock erase polys protected:',butt)
view=F.load_view(VJ)
c=F.load_rgb(f'{ST}/C_{src}.png'); b=F.load_rgb(f'{ST}/B_{src}.png')
res=F.apply_view(view,c,b,erase=True,maps_dir=os.path.join(F.HERE,'maps'))
acc=F.acceptance(view,res,c,b)
bad=[x for x in acc if not x['ok']]
print('acceptance:',len(acc),'checks,',len(bad),'failed')
for x in bad: print('  FAIL',x)
F.save_rgb(res['clothed'],f'{ST}/C_{dst}.png'); F.save_rgb(res['bare'],f'{ST}/B_{dst}.png')
import numpy as np
np.save(f'{ST}/{dst}_removed_bare.npy',res['removed_bare']); np.save(f'{ST}/{dst}_removed_clothed.npy',res['removed_clothed'])
json.dump({k:(v.tolist() if hasattr(v,'tolist') else v) for k,v in res['summary'].items()} if isinstance(res['summary'],dict) else str(res['summary']),open(f'{ST}/{dst}_summary.json','w'),default=str,indent=1)
print(res['summary'])
