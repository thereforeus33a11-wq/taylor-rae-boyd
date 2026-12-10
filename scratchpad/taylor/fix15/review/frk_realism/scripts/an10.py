import json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
SEG=["hand","forearm","upperarm","shoulder","torso_neck","torso_breast","torso_mid","torso_pelvis","thigh","knee","shank","foot"]
for v in ['front','back','herleft','herright']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    xy=np.array([[d['x'],d['y']] for d in json.load(open(FR+'/demo/%s_dots.json'%v)) if d['kind']==0])
    zone=M['m_zone']; dens=M['dens']; vb=M['m_vis_bare']; sil=M['m_sil_dist']; seg=M['p_seg']; pt=M['patch']
    H,W=zone.shape
    ix=np.clip(xy[:,0].astype(int),0,W-1); iy=np.clip(xy[:,1].astype(int),0,H-1)
    out=[]
    for nm,sel in [('all',np.ones_like(vb)),('sil<25',sil<25),('sil>=25',sil>=25)]:
        m=(zone==1)&vb&sel&(pt<3)
        n=m[iy,ix].sum(); e=dens[m].sum()/2500
        out.append('%s %.2f'%(nm,n/e))
    print(v,'scatter drawn/map:', ' | '.join(out), '  frac of scatter area within 25px of outline: %.2f'%((((zone==1)&vb&(pt<3)&(sil<25)).sum())/(((zone==1)&vb&(pt<3)).sum())))
