import sys, json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
import check_repaint15 as CR
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_tool'
v=sys.argv[1]; es=[float(x) for x in sys.argv[2:]]
view=F.load_view(v)
c=F.load_rgb('%s/in/%s_clothed_clean.png'%(R,v)); b=F.load_rgb('%s/in/%s_bare_clean.png'%(R,v))
m0=F.view_masks15(c,b,view)
tee0=m0['zone']==F.Z_TEE
for e in es:
    CR.MED_E=e
    c2,b2,info=CR.repaint(c,b,m0)
    r=F.apply_view15(view,c2,b2)
    st=F.stats15(view,r,detect=False)
    acc=F.acceptance15(view,r,st)
    m1=r['masks']; z=m1['zone']
    share={F.ZONE_NAMES[k]:round(float((z[tee0]==k).mean()),3) for k in (1,2,3)}
    bad=[(x['name'],x['value']) for x in acc if not x['ok']]
    names=[x['name'] for x in acc]
    print(v,'MED e=%.2f'%e,'levels',{F.ZONE_NAMES[k]:(round(x,2) if x is not None else None) for k,x in m1['levels'].items()},
          'thr',{F.ZONE_NAMES[k]:round(x,3) for k,x in m1['thr'].items()},'old TEE px now:',share,
          'checks',len(acc),'failed',bad, 'tee checks present:',[n for n in names if n.startswith('tee_')], flush=True)
    F.save_rgb(r['bare'],'%s/rp_e/%s_e%.2f_bare_v15.png'%(R,v,e)); F.save_rgb(b2,'%s/rp_e/%s_e%.2f_bare_rp.png'%(R,v,e))
    np.save('%s/rp_e/%s_e%.2f_map.npy'%(R,v,e), r['dens'].astype(np.float32))
