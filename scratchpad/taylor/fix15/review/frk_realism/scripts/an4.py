import json, numpy as np, sys
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
v='back'
M=np.load(R+'/masks/%s_masks.npz'%v)
names=json.load(open(R+'/masks/%s_partnames.json'%v))
dots=json.load(open(FR+'/demo/%s_dots.json'%v))
xy=np.array([[d['x'],d['y']] for d in dots]); kind=np.array([d['kind'] for d in dots])
F=xy[kind==0]
zone=M['m_zone']; lab=M['p_label']; dens=M['dens']; visb=M['m_vis_bare']; pt=M['patch']
H,W=zone.shape
tan=(zone==1)&visb
ix=np.clip(F[:,0].astype(int),0,W-1); iy=np.clip(F[:,1].astype(int),0,H-1)
for li,nm in enumerate(names):
    if not nm.startswith('leg'): continue
    part=(lab==li+1)&tan
    print('==',nm)
    for y0 in range(1150,1900,75):
        rows=part[y0:y0+75]
        xs=np.nonzero(rows.any(0))[0]
        if len(xs)<20: continue
        xa,xb=xs.min(),xs.max()
        # split into 4 quarters by x
        qs=np.linspace(xa,xb+1,5).astype(int)
        out=[]
        for q in range(4):
            m=np.zeros_like(part); m[y0:y0+75,qs[q]:qs[q+1]]=part[y0:y0+75,qs[q]:qs[q+1]]
            A=m.sum(); n=m[iy,ix].sum()
            out.append('%5.1f/%5.1f'%(n/A*2500 if A else 0, dens[m].mean() if A else 0))
        print('  y %d-%d x %d-%d  quarters(img L->R) drawn/map: %s'%(y0,y0+75,xa,xb,'  '.join(out)))
