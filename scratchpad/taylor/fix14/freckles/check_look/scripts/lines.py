import sys, pickle, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ['back','front','herleft','herright']:
    R=pickle.load(open(FR+f"/check_look/run/{v}.pkl","rb"))
    sh=R['tan'].shape
    for img in ['bare','clothed']:
        clean=R['clean_'+img]
        L=F.lum(clean.astype(np.float32))
        # generic dark-stroke detector: darker than local median by >12 (radius 7), elongated or ink
        bg=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),15).astype(np.float32)
        dk=(bg-L)>10
        ink=L<110
        strokes=dk|ink
        # remove small blobs (old freckle remnants) : keep comps >= 25 px
        n,lab,st,_=cv2.connectedComponentsWithStats(strokes.astype(np.uint8),8)
        keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=25
        strokes=keep[lab]
        dS=cv2.distanceTransform((~strokes).astype(np.uint8),cv2.DIST_L2,5)
        vis=R['vis_'+img]
        dV=cv2.distanceTransform(vis.astype(np.uint8),cv2.DIST_L2,5)  # distance to nearest non-visible
        kept=R['kept_'+img]; D=R['allD'][kept]; ar=R['area_of'][kept]
        x=np.clip(D[:,0].round().astype(int),0,sh[1]-1); y=np.clip(D[:,1].round().astype(int),0,sh[0]-1)
        r=D[:,2]/2
        gapS=dS[y,x]-r; gapV=dV[y,x]-r
        print(f"== {v} {img}: drawn {len(D)}; edge-gap to strokes(<2px): {(gapS<2).sum()}  (<1px): {(gapS<1).sum()};  to non-visible (<2.5): {(gapV<2.5).sum()}")
        for i in np.nonzero(gapS<2)[0][:12]:
            print(f"     close-to-stroke: {ar[i]} ({D[i,0]:.0f},{D[i,1]:.0f}) d={D[i,2]:.2f} tone={D[i,5]:.2f} gap={gapS[i]:.1f}")
        # isolation
        if len(D)>3:
            P=D[:,:2].astype(np.float64); dm=np.sqrt(((P[:,None,:]-P[None,:,:])**2).sum(-1)); dd=np.sort(dm,1)[:,:3]
            for an in np.unique(ar):
                m=ar==an
                nn=dd[m,1]; nn2=dd[m,2]
                iso=np.nonzero(m & (dd[:,1]>28))[0]
                print(f"   {an}: n={m.sum()} NN med {np.median(nn):.1f} p90 {np.percentile(nn,90):.1f} max {nn.max():.1f}; NN>28px: {len(iso)} " + ' '.join(f"({D[i,0]:.0f},{D[i,1]:.0f};{dd[i,1]:.0f})" for i in iso[:8]))
