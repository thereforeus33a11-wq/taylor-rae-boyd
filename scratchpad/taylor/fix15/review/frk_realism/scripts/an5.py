import json, numpy as np, sys
from scipy.spatial import cKDTree
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
SEG=["hand","forearm","upperarm","shoulder","torso_neck","torso_breast","torso_mid","torso_pelvis","thigh","knee","shank","foot"]
for v in ['front','back','herleft','herright']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    names=json.load(open(R+'/masks/%s_partnames.json'%v))
    dots=json.load(open(FR+'/demo/%s_dots.json'%v))
    xy=np.array([[d['x'],d['y']] for d in dots]); kind=np.array([d['kind'] for d in dots])
    F=xy[kind==0]
    zone=M['m_zone']; lab=M['p_label']; seg=M['p_seg']; dens=M['dens']; visb=M['m_vis_bare']; pt=M['patch']; sil=M['m_sil_dist']
    H,W=zone.shape
    ix=np.clip(F[:,0].astype(int),0,W-1); iy=np.clip(F[:,1].astype(int),0,H-1)
    tan=(zone==1)&visb&(sil>20)
    print('==',v)
    for sname,sel in [('patch',pt>50),('thigh scatter',(seg==8)&(pt<3)),('shank',(seg==10)),('forearm',(seg==1)),('upperarm',seg==2),('torso_mid',seg==6)]:
        reg=tan&sel
        A=reg.sum()
        if A<5000: continue
        inr=reg[iy,ix]; P=F[inr]
        # quadrat counts in 40x40 windows fully inside region
        q=40; counts=[]; exp=[]
        for y in range(0,H-q,q):
            for x in range(0,W-q,q):
                w=reg[y:y+q,x:x+q]
                if w.mean()<0.98: continue
                c=((P[:,0]>=x)&(P[:,0]<x+q)&(P[:,1]>=y)&(P[:,1]<y+q)).sum()
                counts.append(c); exp.append(dens[y:y+q,x:x+q].mean()*q*q/2500)
        counts=np.array(counts); exp=np.array(exp)
        # dispersion index relative to the map expectation
        if len(counts)>5:
            vmr=np.var(counts-exp)/max(np.mean(exp),1e-6)
        else: vmr=float('nan')
        # Clark-Evans
        if len(P)>10:
            t=cKDTree(P); d,_=t.query(P,k=2); nn=d[:,1]
            lam=len(P)/A; R_=nn.mean()/(0.5/np.sqrt(lam))
            frac_close=(nn<4).mean()
        else: R_=frac_close=float('nan')
        print('  %-14s A=%7d n=%5d dens=%5.1f  CE_R=%.2f  nn<4px=%.2f  quadrats=%d VMR(resid)=%.2f'%(sname,A,len(P),len(P)/A*2500,R_,frac_close,len(counts),vmr))
