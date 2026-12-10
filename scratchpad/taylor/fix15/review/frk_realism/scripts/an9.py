import json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
SEG=["hand","forearm","upperarm","shoulder","torso_neck","torso_breast","torso_mid","torso_pelvis","thigh","knee","shank","foot"]
st={}
for v in ['herleft','herright']:
    M=np.load(R+'/masks/%s_masks.npz'%v)
    xy=np.array([[d['x'],d['y']] for d in json.load(open(FR+'/demo/%s_dots.json'%v)) if d['kind']==0])
    zone=M['m_zone']; dens=M['dens']; vb=M['m_vis_bare']; seg=M['p_seg']; th=M['p_theta']; lab=M['p_label']
    if v=='herright':
        # mirror to herleft frame
        zone=zone[:,::-1]; dens=dens[:,::-1]; vb=vb[:,::-1]; seg=seg[:,::-1]; th=th[:,::-1]; lab=lab[:,::-1]
        xy=xy.copy(); xy[:,0]=1663-xy[:,0]
    H,W=zone.shape
    ix=np.clip(xy[:,0].astype(int),0,W-1); iy=np.clip(xy[:,1].astype(int),0,H-1)
    st[v]=(zone,dens,vb,seg,ix,iy,lab)
names=json.load(open(R+'/masks/herleft_partnames.json'))
print(names)
z1,d1,v1,s1,ix1,iy1,l1=st['herleft']; z2,d2,v2,s2,ix2,iy2,l2=st['herright']
print('map identical (mirrored):', np.abs(d1-d2).max())
for si,sn in enumerate(SEG):
    for li,ln in enumerate(names):
        m1=(z1==1)&v1&(s1==si)&(l1==li+1); m2=(z2==1)&v2&(s2==si)&(l2==li+1)
        if m1.sum()<3000: continue
        n1=m1[iy1,ix1].sum(); n2=m2[iy2,ix2].sum()
        e1=d1[m1].sum()/2500; e2=d2[m2].sum()/2500
        print('%-12s %-8s herleft n=%4d exp %6.1f (%.2f)  herright n=%4d exp %6.1f (%.2f)'%(sn,ln,n1,e1,n1/e1,n2,e2,n2/e2))
