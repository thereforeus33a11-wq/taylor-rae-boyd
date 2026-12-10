import cv2, numpy as np, sys, json
T=cv2.imread('../../tall5/T5.png'); g0=cv2.cvtColor(T,cv2.COLOR_BGR2GRAY)
res={}
for m in ['seedream-v5-5-edit','qwen-image-3-pro-edit','grok-imagine-image-2-0-edit']:
    I=cv2.imread(f'raw_{m}.png'); I=cv2.resize(I,(1936,2903),interpolation=cv2.INTER_CUBIC)
    g1=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)
    orb=cv2.SIFT_create(8000)
    k0,d0=orb.detectAndCompute(g0,None); k1,d1=orb.detectAndCompute(g1,None)
    bf=cv2.BFMatcher(); ms=bf.knnMatch(d1,d0,k=2)
    good=[a for a,b in ms if a.distance<0.75*b.distance]
    p1=np.float32([k1[a.queryIdx].pt for a in good]); p0=np.float32([k0[a.trainIdx].pt for a in good])
    A,inl=cv2.estimateAffinePartial2D(p1,p0,method=cv2.RANSAC,ransacReprojThreshold=3)
    W=cv2.warpAffine(I,A,(1936,2903),flags=cv2.INTER_CUBIC,borderValue=(12,12,12))
    cv2.imwrite(f'work/reg_{m}.png',W)
    # per-region residual check: local matches error by region
    r=np.linalg.norm((p1@A[:,:2].T+A[:,2])-p0,axis=1)
    regs={'head':(800,150,1100,560),'armL':(150,600,700,1200),'armR':(1200,600,1800,1200),'belly':(650,1040,1450,1200),'legs':(400,1200,1500,2900)}
    out={}
    for n,(x0,y0,x1,y1) in regs.items():
        sel=(p0[:,0]>x0)&(p0[:,0]<x1)&(p0[:,1]>y0)&(p0[:,1]<y1)&(r<15)
        if sel.sum()>3:
            d=(p1[sel]@A[:,:2].T+A[:,2])-p0[sel]; out[n]=[int(sel.sum()),np.round(np.median(d,0),1).tolist()]
    res[m]={'A':np.round(A,4).tolist(),'inliers':int(inl.sum()),'n':len(good),'regional_median_offset':out}
    print(m,json.dumps(res[m]))
json.dump(res,open('work/register.json','w'),indent=1)
