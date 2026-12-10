import json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
for v in ['herleft','herright','back']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    dots=json.load(open(FR+'/demo/%s_dots.json'%v))
    xy=np.array([[d['x'],d['y']] for d in dots if d['kind']==0])
    zone=M['m_zone']; dens=M['dens']; vb=M['m_vis_bare']; pt=M['patch']; sil=M['m_sil_dist']; seg=M['p_seg']; th=M['p_theta']
    H,W=zone.shape
    ix=np.clip(xy[:,0].astype(int),0,W-1); iy=np.clip(xy[:,1].astype(int),0,H-1)
    phi=np.abs(((th-180)+180)%360-180)
    tan=(zone==1)&vb
    print('==',v)
    for nm,sel in [('patch>=40 all',pt>=40),('patch>=40 sil<30',(pt>=40)&(sil<30)),('patch>=40 sil>=30',(pt>=40)&(sil>=30)),('thigh phi<45',(seg==8)&(phi<45)),('thigh phi<45 & y<fold+150', (seg==8)&(phi<45)&(pt>10))]:
        m=tan&sel; A=m.sum()
        if A<200: print('  %-26s A=%d'%(nm,A)); continue
        n=m[iy,ix].sum()
        print('  %-26s A=%6d drawn %5.1f map %5.1f'%(nm,A,n/A*2500,dens[m].mean()))
