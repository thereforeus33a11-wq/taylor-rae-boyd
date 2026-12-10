import sys, os
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
sys.path.insert(0,FR); import freckles14 as F
view=F.load_view('herleft'); c=F.load_rgb('w/pre_c.png'); b=F.load_rgb('w/pre_b.png')
res=F.apply_view(view,c,b,erase=False,maps_dir=os.path.join(F.HERE,'maps'))
acc=F.acceptance(view,res,c,b)
print('checks',len(acc),'failed',sum(not x['ok'] for x in acc))
F.save_rgb(res['clothed'],'w/dry_c.png'); F.save_rgb(res['bare'],'w/dry_b.png')
