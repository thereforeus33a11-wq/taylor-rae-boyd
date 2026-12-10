import json, numpy as np, cv2, sys
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
v=sys.argv[1]
M=np.load(R+'/masks/%s_masks.npz'%v)
names=json.load(open(R+'/masks/%s_partnames.json'%v))
dots=json.load(open(FR+'/demo/%s_dots.json'%v))
xy=np.array([[d['x'],d['y']] for d in dots]); kind=np.array([d['kind'] for d in dots])
F=xy[kind==0]
zone=M['m_zone']; lab=M['p_label']; seg=M['p_seg']; dden=M['d_den']; dens=M['dens']; sil=M['m_sil_dist']; visb=M['m_vis_bare']
print('d_den range in tan', np.percentile(dden[zone==1],[1,50,99]), 'in denim', np.percentile(dden[zone==3],[1,50,99]))
H,W=zone.shape
ix=np.clip(F[:,0].astype(int),0,W-1); iy=np.clip(F[:,1].astype(int),0,H-1)
def dens_in(mask):
    a=mask.sum(); n=mask[iy,ix].sum(); return n/a*2500 if a>0 else float('nan'), int(n), int(a)
SEG=["hand","forearm","upperarm","shoulder","torso_neck","torso_breast","torso_mid","torso_pelvis","thigh","knee","shank","foot"]
tan=(zone==1)&visb
# distance from denim tan line bins, legs+pelvis
for li,nm in enumerate(names):
    if not nm.startswith('leg') and nm!='torso': continue
    part=(lab==li+1)
    print('==',nm)
    for a,b in [(-99,0),(0,4),(4,8),(8,12),(12,20),(20,30),(30,45),(45,70),(70,100),(100,150),(150,250),(250,400),(400,700)]:
        m=part&tan&(dden>=a)&(dden<b)&((seg==8)|(seg==7)|(seg==9))
        d,n,A=dens_in(m); mp=dens[m].mean()*1 if A else 0
        if A>200: print('  d_den %4d-%4d  drawn %5.1f  map %5.1f  n=%d A=%d'%(a,b,d,mp,n,A))
print('--- map components near the denim line (torso + thigh, tan, visible)')
gd=M['g_den']; pt=M['patch']; sc=M['scatter']
reg=tan&((seg==7)|(seg==8))
for a,b in [(0,2),(2,4),(4,6),(6,8),(8,10),(10,12),(12,16),(16,24),(24,40)]:
    m=reg&(dden>=a)&(dden<b)&(pt>1 if pt.ndim==2 else True)
    if m.sum()>50:
        print('  %2d-%2d  g_den %.2f  patch %.1f  scatter %.1f  dens %.1f  n=%d'%(a,b,gd[m].mean(),pt[m].mean() if pt.ndim==2 else -1,sc[m].mean() if sc.ndim==2 else -1,dens[m].mean(),m.sum()))
