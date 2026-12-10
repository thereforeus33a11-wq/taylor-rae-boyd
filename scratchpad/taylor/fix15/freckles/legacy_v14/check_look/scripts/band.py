import sys, pickle, numpy as np, cv2, json
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ['back','herleft','herright']:
    R=pickle.load(open(FR+f"/check_look/run/{v}.pkl","rb"))
    sh=R['tan'].shape
    kb=R['kept_bare']; D=R['allD'][kb]; ar=R['area_of'][kb]
    for an,a in R['view']['areas'].items():
        if a['kind']!='butt': continue
        sup=(F.poly_mask(sh,a['support'])&R['vis_bare']).astype(np.float32)
        DD=D[ar==an]
        acc=np.zeros(sh,np.float32)
        for x,y in DD[:,:2]: acc[int(y),int(x)]+=1
        s=18
        num=cv2.GaussianBlur(acc,(0,0),s); den=cv2.GaussianBlur(sup,(0,0),s)
        dens=np.where(den>0.3,num/np.maximum(den,1e-3)*2500,np.nan)
        tl=np.array(a['tan_line'],np.float32)
        # resample tan line
        seg=np.diff(tl,axis=0); L=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(L)]
        ts=np.arange(0,cum[-1],15)
        pts=np.array([np.interp(ts,cum,tl[:,0]),np.interp(ts,cum,tl[:,1])]).T
        tang=np.gradient(pts,axis=0); tang/=np.linalg.norm(tang,axis=1,keepdims=True)+1e-6
        nrm=np.stack([-tang[:,1],tang[:,0]],1)
        # orient normal toward pale side
        tanb=R['tan']>0.5
        t=[]
        for p,n in zip(pts,nrm):
            q=(p+20*n).astype(int)
            if 0<=q[1]<sh[0] and 0<=q[0]<sh[1]: t.append(tanb[q[1],q[0]])
        if np.mean(t)>0.5: nrm=-nrm
        print(f"== {v} {an}: tan line length {cum[-1]:.0f}px; rows = offset (+pale side), cols = along tan line every 15px")
        for off in [120,90,60,30,0,-30,-60]:
            vals=[]
            for p,n in zip(pts,nrm):
                q=(p+off*n).astype(int)
                if 0<=q[1]<sh[0] and 0<=q[0]<sh[1] and not np.isnan(dens[q[1],q[0]]): vals.append(f"{dens[q[1],q[0]]:3.0f}")
                else: vals.append("  .")
            print(f"  {off:+4d}: "+' '.join(vals))
        # save heat image
        im=F.load_rgb(FR+f"/demo/{v}_bare.png").astype(np.float32)
        hm=np.nan_to_num(dens)/60.0; hm=np.clip(hm,0,1)
        col=cv2.applyColorMap((hm*255).astype(np.uint8),cv2.COLORMAP_JET)[...,::-1].astype(np.float32)
        m=~np.isnan(dens)
        ov=im.copy(); ov[m]=im[m]*0.5+col[m]*0.5
        ov=ov.astype(np.uint8)
        cv2.polylines(ov,[tl.astype(np.int32)],False,(255,255,255),1)
        if a.get('hem'): cv2.polylines(ov,[np.array(a['hem'],np.int32)],False,(0,0,0),1)
        ys,xs=np.nonzero(sup>0); 
        c=ov[ys.min():ys.max(),xs.min():xs.max()]
        c=cv2.resize(c,(c.shape[1]*2,c.shape[0]*2),interpolation=cv2.INTER_NEAREST)
        F.save_rgb(c,FR+f"/check_look/{v}_{an}_drawn_density.png")
