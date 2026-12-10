# s23: freckles with the shared tool fix14/freckles (v14b, READY), applied LAST, unchanged view json (maps/back.json).
# 1. F.erase_view removes the old v13 body freckles (shoulders, lower back, the few left on the buttocks).
# 2. One repair of MY art, not of the field: on the her-left gluteal-fold tail (x 655-672, y 1229-1244) the erase
#    smeared the line tip into a dark blob, so those pixels are put back from the input (same in both images).
# 3. F.apply_view(..., erase=False) on the clean pair renders the calibrated field into both images; acceptance list.
import sys, os, json
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
sys.path.insert(0,FR); sys.path.insert(0,D+'/tools')
import freckles14 as F, numpy as np
from common14 import ST
src,dst=sys.argv[1],sys.argv[2]
view=F.load_view('back')
c=F.load_rgb(f'{ST}/C_{src}.png'); b=F.load_rgb(f'{ST}/B_{src}.png')
cc,cb,rem_c,rem_b=F.erase_view(view,c,b)
x0,y0,x1,y1=655,1229,673,1245
nb=int((np.abs(cb[y0:y1,x0:x1].astype(int)-b[y0:y1,x0:x1,:3].astype(int)).max(-1)>0).sum())
cc[y0:y1,x0:x1]=c[y0:y1,x0:x1,:3]; cb[y0:y1,x0:x1]=b[y0:y1,x0:x1,:3]
print('fold-tail pixels restored (bare):',nb)
res=F.apply_view(view,cc,cb,erase=False,maps_dir=os.path.join(FR,'maps'))
acc=F.acceptance(view,res,cc,cb)
bad=[x for x in acc if not x['ok']]
print('acceptance:',len(acc),'checks,',len(bad),'failed')
for x in bad: print('  FAIL',x)
F.save_rgb(res['clothed'],f'{ST}/C_{dst}.png'); F.save_rgb(res['bare'],f'{ST}/B_{dst}.png')
F.save_rgb(cc,f'{D}/work/clothed_clean.png'); F.save_rgb(cb,f'{D}/work/bare_clean.png')
F.save_layer(f'{D}/work/freckles_layer.npz',res['layer'])
json.dump({k:F.dots_to_json(v) for k,v in res['dots'].items()},open(f'{D}/work/freckles_dots.json','w'))
np.save(f'{ST}/{dst}_removed_bare.npy',rem_b); np.save(f'{ST}/{dst}_removed_clothed.npy',rem_c)
json.dump({'acceptance':acc,'summary':res['summary']},open(f'{D}/work/freckles_stats.json','w'),default=lambda o: o.tolist() if hasattr(o,'tolist') else str(o),indent=1)
for k,v in res['summary'].items(): print(k,{kk:vv for kk,vv in v.items() if kk!='visible_1x'})
