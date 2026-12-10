import sys, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
from PIL import Image
d=sys.argv[1]; v=sys.argv[2]
view=F.load_view(v)
L=lambda p: np.asarray(Image.open(p).convert('RGB'))
c=L('%s/%s_clothed_rp.png'%(d,v)); b=L('%s/%s_bare_rp.png'%(d,v))
r=F.apply_view15(view,c,b)
st=F.stats15(view,r,detect=False); acc=F.acceptance15(view,r,st)
m=r['masks']; z=m['zone']
tee=np.load('%s/%s_rp_tee.npy'%(d,v)); din=np.load('%s/%s_rp_din.npy'%(d,v)); deep=tee&(din>45)
print(d,v,'deep e median %.2f'%np.median(m['e'][deep]),'first-pass frac<0.6: %.2f'%(m['e'][deep]<0.6).mean(),'levels',{F.ZONE_NAMES[k]:(round(x,2) if x is not None else None) for k,x in m['levels'].items()},
 'thr',{F.ZONE_NAMES[k]:round(x,3) for k,x in m['thr'].items()},'deep-MED zone share',{F.ZONE_NAMES[k]:round(float((z[deep]==k).mean()),3) for k in (1,2,3)},
 'TEE px',int((z==2).sum()),'checks',len(acc),'failed',[(x['name'],x['value']) for x in acc if not x['ok']])
tz=st['zones']
for k in sorted(tz):
    if k.startswith(('torso_breast','shoulder','upperarm','torso_neck')):
        print('   zone',k,'area',tz[k]['area_px'],'map_mean',round(tz[k]['map_mean'],1))
np.save('%s/%s_map_rp.npy'%(d,v), r['dens'].astype(np.float32))
F.save_rgb(r['bare'],'%s/%s_bare_rp_v15.png'%(d,v))
F.save_rgb(r['clothed'],'%s/%s_clothed_rp_v15.png'%(d,v))
