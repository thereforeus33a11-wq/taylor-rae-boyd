"""Replace Q's two notched buttock highlight blobs with clean smooth ellipses (same colour lift, same place)."""
from common import *
def fix_highlights(img):
    out=img.copy()
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for (x0,y0,x1,y1) in [(712,1022,775,1095),(900,1022,975,1095)]:
        sub=img[y0:y1,x0:x1]; l=sub.mean(2)
        base_m=l<np.percentile(l,40)+4
        base=np.stack([cv2.GaussianBlur(sub[...,i]*base_m,(0,0),8)/np.maximum(cv2.GaussianBlur(base_m.astype(np.float32),(0,0),8),1e-3) for i in range(3)],-1)
        hm=(l-base.mean(2))>7
        n,lab,st,_=cv2.connectedComponentsWithStats(hm.astype(np.uint8))
        k=1+np.argmax(st[1:,4]); blob=lab==k
        lift=(sub[blob]-base[blob]).mean(0)
        cnts,_=cv2.findContours(blob.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        (cx,cy),(ma,MA),ang=cv2.fitEllipse(max(cnts,key=len))
        # remove the blob (and its soft fringe) -> base
        rm=cv2.dilate(blob.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
        rm=cv2.GaussianBlur(rm,(0,0),1.0)
        clean=sub*(1-rm[...,None])+base*rm[...,None]
        # smooth ellipse, a little smaller than the blob's fitted ellipse
        ss=4; h,w=sub.shape[:2]
        im=Image.new('L',(w*ss,h*ss),0); dr=ImageDraw.Draw(im)
        t=np.linspace(0,2*np.pi,90); a_=ma/2*0.86; b_=MA/2*0.86; th=np.deg2rad(ang)
        X=cx+a_*np.cos(t)*np.cos(th)-b_*np.sin(t)*np.sin(th); Y=cy+a_*np.cos(t)*np.sin(th)+b_*np.sin(t)*np.cos(th)
        dr.polygon([(X[i]*ss,Y[i]*ss) for i in range(len(t))],fill=255)
        e=np.array(im.resize((w,h),Image.BOX)).astype(np.float32)/255.
        e=cv2.GaussianBlur(e,(0,0),0.6)
        new=clean+e[...,None]*lift[None,None,:]
        # keep freckles that sit on top (darker than base) untouched
        dark=(l<base.mean(2)-12)
        new[dark]=sub[dark]
        out[y0:y1,x0:x1]=new
        print('highlight',x0,y0,'ellipse',round(cx+x0),round(cy+y0),round(ma),round(MA),round(ang),'lift',lift.round(1))
    return out
