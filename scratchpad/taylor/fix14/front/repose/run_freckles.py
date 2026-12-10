import os, sys, json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/fr'
sys.path.insert(0,FR)
import freckles14 as F
erase = (sys.argv[1]=='erase') if len(sys.argv)>1 else False
tag = sys.argv[2] if len(sys.argv)>2 else 'run'
view=F.load_view(OUT+'/front.json')
c=F.load_rgb(OUT+'/clothed_pre_freckles.png'); b=F.load_rgb(OUT+'/bare_pre_freckles.png')
res=F.apply_view(view,c,b,erase=erase,maps_dir=OUT+'/maps')
acc=F.acceptance(view,res,c,b)
bad=[x for x in acc if not x['ok']]
F.save_rgb(res['clothed'],OUT+'/clothed_%s.png'%tag); F.save_rgb(res['bare'],OUT+'/bare_%s.png'%tag)
F.save_rgb(res['clean_clothed'],OUT+'/clothed_clean_%s.png'%tag); F.save_rgb(res['clean_bare'],OUT+'/bare_clean_%s.png'%tag)
F.save_layer(OUT+'/freckles_layer_%s.npz'%tag,res['layer'])
json.dump({k:F.dots_to_json(v) if hasattr(F,'dots_to_json') else None for k,v in res['dots'].items()},open(OUT+'/dots_%s.json'%tag,'w'))
json.dump(dict(summary=res['summary'],acceptance=acc),open(OUT+'/stats_%s.json'%tag,'w'),default=str,indent=1)
print('summary',res['summary'])
print('acceptance',len(acc),'checks',len(bad),'failed')
for x in bad: print('  FAIL',x)
for x in acc: print('  ',x.get('name'),x.get('value'),x.get('ok'))
