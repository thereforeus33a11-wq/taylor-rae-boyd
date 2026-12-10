import sys, pickle, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ['back','front','herleft','herright']:
    R=pickle.load(open(FR+f"/check_look/run/{v}.pkl","rb"))
    sh=R['tan'].shape; tanb=R['tan']>0.5
    dp=cv2.distanceTransform((~tanb).astype(np.uint8),cv2.DIST_L2,5); dt=cv2.distanceTransform(tanb.astype(np.uint8),cv2.DIST_L2,5)
    sd=np.where(tanb,-dt,dp)
    kb=R['kept_bare']; D=R['allD'][kb]; ar=R['area_of'][kb]
    for an,a in R['view']['areas'].items():
        if a['kind']!='shoulder': continue
        sup=F.poly_mask(sh,a['support'])&R['vis_bare']
        DD=D[ar==an]; x=DD[:,0].astype(int); y=DD[:,1].astype(int); s=sd[y,x]
        dens=R['dens'][an]
        out=[]
        for b0,b1 in [(-120,-60),(-60,-30),(-30,0),(0,30),(30,60),(60,120),(120,300)]:
            m=sup&(sd>=b0)&(sd<b1)
            if m.sum()<200: continue
            n=((s>=b0)&(s<b1)).sum()
            out.append(f"[{b0},{b1}): drawn {n/m.sum()*2500:4.1f} exp {dens[m].mean():4.1f} (A{m.sum()})")
        print(v,an,'n',len(DD),' | '.join(out))
