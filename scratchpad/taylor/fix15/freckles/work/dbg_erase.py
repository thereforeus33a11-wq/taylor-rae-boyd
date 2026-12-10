import sys, numpy as np, cv2, math
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/'
v=sys.argv[1]; img=F.load_rgb(T+v+'/'+sys.argv[2]+'_v13.png')
for xy in sys.argv[3:]:
    X,Y=[int(t) for t in xy.split(',')]
    x0c,y0c=X-60,Y-60
    crop=img[y0c:Y+61,x0c:X+61].copy()
    reg=F.fill_small_holes(F.skin_mask(crop),60,crop)
    out=crop.astype(np.float32); L=F.lum(out)
    dark=cv2.morphologyEx(L,cv2.MORPH_CLOSE,F.disk(7))-L
    lines=F.line_mask(crop,reg); ok=reg&~lines
    hp = L - cv2.medianBlur(np.clip(np.round(L), 0, 255).astype(np.uint8), 5).astype(np.float32)
    noise = 1.4826 * cv2.medianBlur(np.clip(np.abs(hp) * 10, 0, 255).astype(np.uint8), 31).astype(np.float32) / 10
    thr=np.maximum(6,4*noise); seeds=(dark>=thr)&ok; seeds_all=(dark>=thr*0.6)&ok
    sb=(dark>=0.45*thr)&ok&cv2.dilate(seeds.astype(np.uint8),F.disk(1)).astype(bool)
    n,lab,st,_=cv2.connectedComponentsWithStats(sb.astype(np.uint8),8)
    dl=F.edt(lines)
    i=lab[60,60] if lab[60,60] else np.bincount(lab[57:64,57:64].ravel())[1:].argmax()+1
    print(xy,'ok here',ok[60,60],'reg',reg[60,60],'line',lines[60,60],'dist line',dl[60,60],'dark',dark[60,60],'thr',thr[60,60],'label',i)
    x0,y0,w,h,ar=st[i]; sl=(slice(y0,y0+h),slice(x0,x0+w)); m=lab[sl]==i
    dv=np.where(m,dark[sl],-1); pk=dv.max(); core=dv>=0.5*pk; cy,cx=np.nonzero(core)
    print(' bbox',w,h,'pk',pk,'core extent',cx.max()-cx.min()+1,cy.max()-cy.min()+1,'n',core.sum())
    r=math.sqrt(core.sum()/math.pi); cxm,cym=x0+cx.mean(),y0+cy.mean()
    gy,gx=np.mgrid[0:121,0:121]; rr=np.hypot(gx-cxm,gy-cym)
    ring=(rr>=r+1.5)&(rr<=r+3.5)&ok&~seeds_all
    print(' ring n',ring.sum(),'frac',(dark[ring]>0.35*pk).mean(), 'ring all', ((rr>=r+1.5)&(rr<=r+3.5)).sum())
