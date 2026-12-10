import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/legs')
from common import *
inp,outn=sys.argv[1],sys.argv[2]
src=load(W+inp); out=src.copy()
BX0,BY0,BX1,BY1=840,1570,1000,1710
reg=src[BY0:BY1,BX0:BX1].copy(); h,w=reg.shape[:2]
R_,G_,B_=reg[...,0],reg[...,1],reg[...,2]; Lr=reg.mean(-1)
fill=((R_-G_<45)&(Lr>120)&(R_>B_)&(G_>B_)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(fill,8); big=1+np.argmax(st[1:,4]); fm=(lab==big).astype(np.uint8)
ys,xs=np.where(fm); pts=np.stack([xs+BX0,ys+BY0],1).astype(float)
C=pts.mean(0); cov=np.cov((pts-C).T); ev,evec=np.linalg.eigh(cov); ax=evec[:,1]
if ax[0]<0: ax=-ax
ang_old=np.degrees(np.arctan2(-ax[1],ax[0])); print('old centre',C.round(2),'old angle',ang_old.round(2))
old=cv2.morphologyEx(fm,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
old=cv2.dilate(old,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0   # fill + ~2px outline + AA
# ---- skin underlay: march outward perpendicular to the axis, sample 3.5 px beyond the old edge ----
TH=np.radians(44.0)
u=np.array([np.cos(TH),-np.sin(TH)]); v=np.array([np.sin(TH),np.cos(TH)])   # v points to the lower-right (lower long side)
under=reg.copy()
def bil(img,x,y):
    x0=int(np.floor(x)); y0=int(np.floor(y)); fx=x-x0; fy=y-y0
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
oy,ox=np.where(old)
for yy,xx in zip(oy,ox):
    p=np.array([xx+BX0,yy+BY0],float); tv=(p-C)@v
    d=v if tv>=0 else -v
    q=p.copy(); k=0
    while k<60:
        qx=int(round(q[0]))-BX0; qy=int(round(q[1]))-BY0
        if not (0<=qx<w and 0<=qy<h) or not old[qy,qx]: break
        q=q+d*0.5; k+=1
    q=q+d*3.5
    under[yy,xx]=bil(src,q[0],q[1])
# smooth the underlay along the axis direction a little (only inside the old mask) to kill sampling noise
U=under.copy()
for yy,xx in zip(oy,ox):
    p=np.array([xx+BX0,yy+BY0],float); acc=np.zeros(3); ws=0
    for s,wgt in [(-2,0.1),(-1,0.2),(0,0.4),(1,0.2),(2,0.1)]:
        q=p+u*s; qx=int(round(q[0]))-BX0; qy=int(round(q[1]))-BY0
        if 0<=qx<w and 0<=qy<h and old[qy,qx]: acc+=under[qy,qx]*wgt; ws+=wgt
    U[yy,xx]=acc/ws
under=U
# ---- new band-aid at 4x ----
S=4; Cn=C.copy()
LEN,WID,RAD=125.0,27.0,9.0
def to4(pt): return ((pt[0]-BX0)*S+(S-1)/2.0, (pt[1]-BY0)*S+(S-1)/2.0)
YY,XX=np.mgrid[0:h*S,0:w*S].astype(float)
PX=(XX-(S-1)/2.0)/S+BX0; PY=(YY-(S-1)/2.0)/S+BY0
tu=(PX-Cn[0])*u[0]+(PY-Cn[1])*u[1]; tv=(PX-Cn[0])*v[0]+(PY-Cn[1])*v[1]
def rrect_sdf(a,b,hl,hw,r):
    # signed distance to rounded rectangle (half-length hl, half-width hw, corner radius r)
    qx=np.abs(a)-(hl-r); qy=np.abs(b)-(hw-r)
    outside=np.hypot(np.maximum(qx,0),np.maximum(qy,0)); inside=np.minimum(np.maximum(qx,qy),0)
    return outside+inside-r
sd=rrect_sdf(tu,tv,LEN/2,WID/2,RAD)
alpha4=np.clip(0.5-sd*S/1.0*0.25,0,1)  # ~1 px (4x) AA at 4x
alpha4=(sd<=0).astype(float)
OUTW=1.7
ol4=((sd<=0)&(sd>-OUTW)).astype(float)
c_base=hexc('C9A88F'); c_up=hexc('D3B8A2'); c_low=hexc('AE8972'); c_ol=hexc('564A3F')
# fill: upper half lighter (soft 2px split at the axis), lower edge darker band (~4px)
f_up=np.clip((0.0-tv)/2.0+0.5,0,1)           # 1 on the upper side
f_low=np.clip((tv-(WID/2-OUTW-4.5))/2.0+0.5,0,1)
col=c_base[None,None,:]*np.ones((h*S,w*S,1))
col=col*(1-f_up[...,None])+c_up*f_up[...,None]
col=col*(1-f_low[...,None])+c_low*f_low[...,None]
# pad
pc_u=8.0; PL,PW,PR=30.0,17.0,3.0
sdp=rrect_sdf(tu-pc_u,tv,PL/2,PW/2,PR)
pad_in=(sdp<=0)
c_pad_up=hexc('D8BFAA'); c_pad_lo=hexc('CDB19B')
pf_up=np.clip((0.0-tv)/2.0+0.5,0,1)
pcol=c_pad_up*pf_up[...,None]+c_pad_lo*(1-pf_up[...,None])
col=np.where(pad_in[...,None],pcol,col)
PADW=1.4
pad_ol=(sdp<=0)&(sdp>-PADW)
col=np.where(pad_ol[...,None],c_ol,col)
col=np.where(ol4[...,None]>0,c_ol,col)
# downsample colour*alpha and alpha
def dn(x): return np.asarray(Image.fromarray(x.astype(np.float32),mode='F').resize((w,h),Image.LANCZOS))
A=np.clip(dn(alpha4),0,1)
premul=np.stack([dn(col[...,i]*alpha4) for i in range(3)],-1)
colr=np.where(A[...,None]>1e-3, premul/np.maximum(A[...,None],1e-3), 0)
colr=np.clip(colr,0,255)
base=np.where(old[...,None],under,reg)
res=A[...,None]*colr+(1-A[...,None])*base
out[BY0:BY1,BX0:BX1]=res
save(out,W+outn)
new=A>0.01
print('old mask px',old.sum(),'new px',new.sum(),'old not covered by new',(old&(A<0.99)).sum())
d=(np.round(out)!=np.round(src)).any(-1); yy,xx=np.where(d); print('changed',d.sum(),'bbox',xx.min(),xx.max(),yy.min(),yy.max())
