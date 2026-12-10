import json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
for v in ['front','back','herleft','herright']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    dots=json.load(open(FR+'/demo/%s_dots.json'%v))
    zone=M['m_zone']; vb=M['m_vis_bare']; vc=M['m_vis_clothed']
    H,W=zone.shape
    k0=[d for d in dots if d['kind']==0]
    zc=np.bincount([zone[int(d['y']),int(d['x'])] for d in k0],minlength=5)
    print(v,'freckle dots by zone none/tan/tee/denim/other:',zc.tolist())
    for d in dots:
        if d['kind']!=0:
            x,y=int(d['x']),int(d['y'])
            print('   spot kind',d['kind'],'at',x,y,'d=%.1f tone=%.2f'%(d['d'],d['tone']),'zone',zone[y,x],'vis_clothed',bool(vc[y,x]))
    # layer check: darkening on denim zone in bare
    z=np.load(FR+'/demo/%s_layer.npz'%v); L=np.zeros(tuple(z['shape']),np.float32); y0,y1,x0,x1=z['box']; L[y0:y1,x0:x1]=z['layer']
    a=np.abs(L).max(-1)>1e-3
    print('   layer px on denim zone:',int((a&(zone==3)).sum()),' on other zone:',int((a&(zone==4)).sum()),' on none:',int((a&(zone==0)).sum()))
