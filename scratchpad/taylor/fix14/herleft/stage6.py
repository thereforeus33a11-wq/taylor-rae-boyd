"""v14 stage 6 (last): freckles with the shared tool fix14/freckles (DECISIONS B), deliverables, compare images.
The pre-freckle images carry no body freckles (they are built from the v13 tan layers, which predate the v13
freckle pass), so the tool runs with erase=False; its acceptance list is printed and saved."""
import sys, os, json
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
HL='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft'
assert os.path.exists(FR+'/READY'), 'freckle tool not READY'
sys.path.insert(0,FR)
import freckles14 as F
os.chdir(HL)
view=F.load_view('herleft')
c=F.load_rgb('w/pre_c.png'); b=F.load_rgb('w/pre_b.png')
res=F.apply_view(view,c,b,erase=False,maps_dir=os.path.join(F.HERE,'maps'))
acc=F.acceptance(view,res,c,b)
bad=[x for x in acc if not x['ok']]
print('acceptance:',len(acc),'checks,',len(bad),'failed')
for x in bad: print('  FAIL',x)
print('summary',res['summary'])
F.save_rgb(res['clothed'],'clothed_v14a.png'); F.save_rgb(res['bare'],'bare_v14a.png')
json.dump({'acceptance':acc,'summary':res['summary'],'dots':{k:F.dots_to_json(v) for k,v in res['dots'].items()}},
          open('w/freckles_herleft.json','w'),default=str,indent=1)
print('stage6 ok')
