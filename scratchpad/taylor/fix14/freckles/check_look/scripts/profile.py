import sys, pickle, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ['back','herleft','herright']:
    R=pickle.load(open(FR+f"/check_look/run/{v}.pkl","rb"))
    sh=R['tan'].shape
    tanb=R['tan']>0.5
    # signed distance to tan boundary: + on pale side
    dp=cv2.distanceTransform((~tanb).astype(np.uint8),cv2.DIST_L2,5)  # distance from tan for pale pixels
    dt=cv2.distanceTransform(tanb.astype(np.uint8),cv2.DIST_L2,5)
    sd=np.where(tanb,-dt,dp)
    kb=R['kept_bare']; D=R['allD'][kb]; ar=R['area_of'][kb]
    for an,a in R['view']['areas'].items():
        if a['kind']!='butt': continue
        sup=F.poly_mask(sh,a['support'])&R['vis_bare']
        DD=D[ar==an]
        x=DD[:,0].astype(int); y=DD[:,1].astype(int)
        s=sd[y,x]
        bins=[-80,-60,-40,-25,-12,0,12,25,40,60,90,130,180,250]
        print(f"== {v} {an}: drawn {len(DD)}  (signed dist to tan line, + = pale side): per50x50")
        row=[]
        for b0,b1 in zip(bins[:-1],bins[1:]):
            m=sup&(sd>=b0)&(sd<b1)
            n=((s>=b0)&(s<b1)).sum()
            row.append(f"[{b0},{b1}):{n/max(m.sum(),1)*2500:5.1f}(A{m.sum()//1000}k)")
        print('  '+'  '.join(row))
        # vertical profile: per y band inside support
        ys=np.nonzero(sup.any(1))[0]; y0,y1=ys.min(),ys.max()
        row=[]
        for yb in range(y0,y1,25):
            m=sup.copy(); m[:yb]=False; m[yb+25:]=False
            n=((y>=yb)&(y<yb+25)).sum()
            if m.sum()>300: row.append(f"y{yb}:{n/m.sum()*2500:4.1f}")
        print('  vertical: '+' '.join(row))
