# section-5 metrics for a black ball at 1x
import numpy as np
def ball_metrics(img, c, d):
    L=img@[0.299,0.587,0.114]
    x0,y0=int(c[0])-12,int(c[1])-12; sub=L[y0:y0+25,x0:x0+25]
    yy,xx=np.mgrid[y0:y0+25,x0:x0+25]+0.5; X=xx-c[0]; Y=yy-c[1]; r=np.hypot(X,Y); R=d/2
    ins=r<=R-0.5; ul=(X+Y)<0; lr=(X+Y)>0
    ring=(r>R+0.5)&(r<R+2.2); far=(r>R+4)&(r<R+7)
    imax=np.argmax(np.where(ins,sub,-1)); my,mx=np.unravel_index(imax,sub.shape)
    q='UL' if (X[my,mx]<0 and Y[my,mx]<0) else 'other'
    sk=np.median(sub[far])
    return dict(max=round(sub[ins].max()), max_quadrant=q, ul_minus_lr=round(sub[ins&ul].mean()-sub[ins&lr].mean(),1),
                halo=round(sub[ring&ul].mean()-sk,1), contact=round(sub[ring&lr].mean()-sub[ring&ul].mean(),1),
                contact_vs_skin=round(sub[ring&lr].mean()-sk,1))
