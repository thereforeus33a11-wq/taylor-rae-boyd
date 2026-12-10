import json, numpy as np, sys
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
for v in ['front','back','herleft','herright']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    dots=json.load(open(FR+'/demo/%s_dots.json'%v))
    xy=np.array([[d['x'],d['y']] for d in dots]); kind=np.array([d['kind'] for d in dots])
    F=xy[kind==0]
    zone=M['m_zone']; dens=M['dens']; visb=M['m_vis_bare']; pt=M['patch']; sil=M['m_sil_dist']; seg=M['p_seg']
    H,W=zone.shape
    ix=np.clip(F[:,0].astype(int),0,W-1); iy=np.clip(F[:,1].astype(int),0,H-1)
    print('==',v)
    for nm,sel in [('scatter',(pt<3)),('patch',pt>40)]:
        reg=((zone==1)|(zone==2))&visb&sel&(seg>=0)
        line=[]
        for a,b in [(0,4),(4,8),(8,12),(12,16),(16,20),(20,25),(25,35),(35,50),(50,80)]:
            m=reg&(sil>=a)&(sil<b); A=m.sum()
            if A<500: continue
            n=m[iy,ix].sum()
            line.append('%d-%d:%.1f/%.1f'%(a,b,n/A*2500,dens[m].mean()))
        print('  %s drawn/map by dist to silhouette: %s'%(nm,'  '.join(line)))
