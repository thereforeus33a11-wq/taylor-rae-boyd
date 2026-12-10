# t07: freckles LAST with the shared tool (fix14/freckles, v14b), on the clean t06g pair, erase=False.
# Only the area definitions (lobes, extent, support, upper) are tuned, in MY copy of the view json (fmaps/back.json);
# maps are (re)built in fmaps/. Render parameters untouched.
# usage: t07_freckles.py <view.json> <tag> [--save]
import sys, os, json
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
ST=D+'/stages2'
sys.path.insert(0,FR)
import freckles14 as F, numpy as np
vj,tag=sys.argv[1],sys.argv[2]
save='--save' in sys.argv
view=F.load_view(vj)
mapsdir=os.path.dirname(os.path.abspath(vj))
cc=F.load_rgb(f'{ST}/C_t06g.png'); cb=F.load_rgb(f'{ST}/B_t06g.png')
res=F.apply_view(view,cc,cb,erase=False,maps_dir=mapsdir)
for n in view['areas']:
    F.save_area_map(res['dens'][n],mapsdir,view,n,cb.shape)
acc=F.acceptance(view,res,cc,cb)
bad=[x for x in acc if not x['ok']]
print('acceptance:',len(acc),'checks,',len(bad),'failed')
for x in bad: print('  FAIL',x)
for x in acc:
    if any(k in x['check'] for k in ('upper','mid','crescent_clothed_mean','tan_near','tan_far','arm','visible_bare','drawn_bare')):
        print('  ',x['area'],x['check'],x['value'],x['limit'],'ok' if x['ok'] else 'FAIL')
out=f'{D}/work/fr/{tag}'
F.save_rgb(res['clothed'],out+'_C.png'); F.save_rgb(res['bare'],out+'_B.png')
if save:
    F.save_layer(f'{D}/work/freckles_layer_v14.npz',res['layer'])
    json.dump({k:F.dots_to_json(v) for k,v in res['dots'].items()},open(f'{D}/work/freckles_dots_v14.json','w'))
    json.dump({'acceptance':acc,'summary':res['summary']},open(f'{D}/work/freckles_stats_v14.json','w'),default=lambda o: o.tolist() if hasattr(o,'tolist') else str(o),indent=1)
np.save(out+'_dens.npy',np.maximum.reduce([res['dens'][n] for n in view['areas']]))
