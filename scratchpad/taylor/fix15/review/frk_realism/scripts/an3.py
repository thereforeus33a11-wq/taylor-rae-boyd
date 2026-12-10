import json, numpy as np, sys
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
for v in ['back','herleft','herright','front']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    dots=json.load(open(FR+'/demo/%s_dots.json'%v))
    xy=np.array([[d['x'],d['y']] for d in dots]); kind=np.array([d['kind'] for d in dots])
    F=xy[kind==0]
    zone=M['m_zone']; dden=M['d_den']; dens=M['dens']; visb=M['m_vis_bare']; pt=M['patch']; ps=M['patch_share']; gd=M['g_den']
    H,W=zone.shape
    ix=np.clip(F[:,0].astype(int),0,W-1); iy=np.clip(F[:,1].astype(int),0,H-1)
    tan=(zone==1)&visb
    print('==',v)
    for nm,sel in [('patch>30',pt>30),('patch<5',pt<5)]:
        print(' ',nm)
        for a,b in [(0,3),(3,6),(6,9),(9,12),(12,18),(18,30),(30,50)]:
            m=tan&sel&(dden>=a)&(dden<b)
            A=m.sum()
            if A<300: continue
            n=m[iy,ix].sum()
            print('    d %2d-%2d drawn %5.1f map %5.1f g_den %.2f patch %5.1f A=%d'%(a,b,n/A*2500,dens[m].mean(),gd[m].mean(),pt[m].mean(),A))
