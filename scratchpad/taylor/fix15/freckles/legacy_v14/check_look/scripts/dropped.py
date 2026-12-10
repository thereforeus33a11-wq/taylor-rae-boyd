import sys, pickle, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ['back','front','herleft','herright']:
    R=pickle.load(open(FR+f"/check_look/run/{v}.pkl","rb"))
    sh=R['tan'].shape
    allD=R['allD']; ar=R['area_of']
    kb=np.zeros(len(allD),bool); kb[R['kept_bare']]=True
    for an,a in R['view']['areas'].items():
        m=ar==an
        sup=F.poly_mask(sh,a['support'])
        # dots inside the silhouette (skin incl. lines) but dropped
        skin=F.skin_mask(R['clean_bare'])
        D=allD[m]; k=kb[m]
        x=D[:,0].astype(int); y=D[:,1].astype(int)
        inskin=skin[y,x]; vis=R['vis_bare'][y,x]
        print(f"{v} {an}: sampled {m.sum()}, drawn {k.sum()}, dropped-but-centre-on-visible-skin {(~k & vis).sum()}, centre-not-visible {(~vis).sum()}")
        # save visualization of dropped (centre on visible skin) dots
        if (~k & vis).sum()>0:
            pass
    # overlay image for back
    if v in ('back','herleft','front'):
        im=F.load_rgb(FR+f"/demo/{v}_bare.png").copy()
        vis=R['vis_bare']
        x=allD[:,0].astype(int); y=allD[:,1].astype(int)
        bad=(~kb)&vis[y,x]
        ov=im.copy()
        ov[~vis]=(ov[~vis]*0.6+np.array([0,0,120])*0.4).astype(np.uint8)
        for i in np.nonzero(bad)[0]:
            cv2.circle(ov,(int(allD[i,0]),int(allD[i,1])),2,(0,200,0),-1)
        F.save_rgb(ov,FR+f"/check_look/{v}_dropped_overlay.png")
