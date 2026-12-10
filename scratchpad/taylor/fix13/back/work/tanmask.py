"""Pale (untanned) mask for the shorts: footprint + waist band + leg-opening crescents."""
from common import *
def gsmooth(y,sig):
    k=int(3*sig); g=np.exp(-0.5*(np.arange(-k,k+1)/sig)**2); g/=g.sum()
    yp=np.pad(y,k,mode='reflect'); return np.convolve(yp,g,mode='valid')
sh=np.array(Image.open('shorts_mask.png'))>0
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# --- waist band: smooth top curve
xs=np.arange(640,1022)
top=np.array([np.where(sh[:,x])[0].min() if sh[:,x].any() else np.nan for x in xs],float)
ok=~np.isnan(top)
topi=np.interp(np.arange(W),xs[ok],top[ok])
topf=gsmooth(topi,6.0)

WB=19.0
band=np.zeros((H,W),np.float32)
for x in range(600,1060):
    t=topf[x]
    band[:,x]=np.clip(yy[:,x]-(t-WB)+0.5,0,1)*(yy[:,x]<t+40)
# limit band to columns near the waistband, with smooth falloff to the silhouettes handled by body clip later
band[:, :600]=0; band[:,1060:]=0
# --- leg openings: hem polylines
def hem_pts(xr, side):
    pts=[]
    for x in xr:
        c=np.where(sh[:,x])[0]
        if len(c): pts.append((x,c.max()))
    return np.array(pts,float)
L=hem_pts(range(590,812),'L'); R=hem_pts(range(850,1067),'R')
def smooth_curve(P,s):
    x=P[:,0]; y=P[:,1]
    return np.c_[x,gsmooth(y,s)]
L=smooth_curve(L,4.0); R=smooth_curve(R,4.0)
def width(t):
    # t=0 outer hip -> 1 crotch
    return 18+26*np.sin(np.clip(t,0,1)*np.pi*0.82)**1.3 - 6*np.clip((t-0.8)/0.2,0,1)
def crescent(P, outer_first):
    if not outer_first: P=P[::-1]
    seg=np.sqrt((np.diff(P,axis=0)**2).sum(1)); s=np.r_[0,np.cumsum(seg)]; tt=s/s[-1]
    # rasterize dense
    img=np.ones((H,W),np.uint8)
    lab=np.zeros((H,W),np.int32)
    Pi=np.round(P).astype(int)
    for k,(x,y) in enumerate(Pi): img[y,x]=0
    d,labels=cv2.distanceTransformWithLabels(img,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    # map label -> t
    zero=np.argwhere(img==0)
    lab2t=np.zeros(labels.max()+1,np.float32)
    lab_at=labels[zero[:,0],zero[:,1]]
    # nearest original index for each zero pixel
    idx={ (y,x):k for k,(x,y) in enumerate(Pi)}
    for (y,x),lb in zip(zero,lab_at): lab2t[lb]=tt[idx[(y,x)]]
    T=lab2t[labels]
    w=width(T)
    m=np.clip(w-d+0.5,0,1)
    return m,T
mL,TL=crescent(L,True); mR,TR=crescent(R,False)
below=~sh
cres=np.maximum(mL,mR)*below
# clip crescent to below/outside the hem region: remove parts above the hem line rows (inside shorts already excluded)
P=np.maximum(np.maximum(band,cres),sh.astype(np.float32))
# smooth the outline of the pale region (natural, 1-2px soft step)
Pb=cv2.GaussianBlur(P,(0,0),2.2)
P=np.clip((Pb-0.5)*1.6+0.5,0,1)
P=cv2.GaussianBlur(P,(0,0),0.7)
np.save('P_shorts.npy',P.astype(np.float16))
save(np.dstack([P*255]*3),'P_shorts.png')
