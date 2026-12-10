"""Feet (spec 8b/9): sole tan line with the same edge in clothed and bare, Y-strap marks (bare), pinker pale soles."""
import sys; sys.path.insert(0,'tools')
from lib import *
from lib import _g1d
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
ff=mask('ff'); ffb=ff>0.5
Tb=load('w/Tb.png'); Tc=load('w/Tc.png')
Lb=lum(Tb); Lc=lum(Tc)
skb=skinness(Tb); skc=skinness(Tc)
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
X=np.arange(W,dtype=np.float32)
# near footbed top (clothed), smooth fit
xs=[];fs=[]
for x in range(690,962):
    r=np.nonzero(ffb[2300:2400,x])[0]
    if not len(r): continue
    s=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)[-1]
    if s[-1]+2300>=2385 and not (798<=x<=848): xs.append(x); fs.append(2300+s[0])
ft=np.polyval(np.polyfit(xs,fs,4),X)
# bare near-foot bottom contour (top of the lowest ink run)
ybn=np.full(W,np.nan)
for x in range(645,968):
    d=np.nonzero(Lb[2330:2400,x]<90)[0]
    if len(d): ybn[x]=2330+np.split(d,np.nonzero(np.diff(d)>1)[0]+1)[-1][0]
ok=~np.isnan(ybn[645:968]); ybs=np.interp(X,np.arange(645,968)[ok],ybn[645:968][ok])
ybs=_g1d(ybs,2.0)
# near-foot dorsum contour (separates near foot below from far foot / far leg above), measured on the bare
nd_pts=[(640,2337),(700,2336),(712,2333),(720,2329),(740,2318),(760,2306),(780,2294),(800,2282),(820,2268),(850,2245)]
nd=np.interp(X,[p[0] for p in nd_pts],[p[1] for p in nd_pts])
# tan line: ~9 px above the footbed along the outer edge, a thin rim under the toes, rising up the heel back
yt_main=ft-9.0
yt_toe=np.maximum(ft-4.5,ybs-11.0)   # rim under the toes: just shows above the footbed in the clothed view
yt=yt_toe*(1-sm(735,800,X))+yt_main*sm(735,800,X)
yt=yt-26.0*sm(902,962,X)
nearreg=((yy>nd[None,:]+1.5)|(xx>=850))&(xx>=636)&(xx<=978)&(yy>=2240)&(yy<=2400)
cov=np.clip(yy-yt[None,:]+0.5,0,1)*nearreg
cov=cv2.GaussianBlur(cov.astype(np.float32),(0,0),0.6)*nearreg
# far foot (bare): thin rim under the big toe / ball, from the toe tip to where the near foot covers it
yfb=np.full(W,np.nan)
for x in range(648,708):
    d=np.nonzero(Lb[2310:2340,x]<90)[0]
    if len(d): yfb[x]=2310+np.split(d,np.nonzero(np.diff(d)>1)[0]+1)[-1][0]
okf=~np.isnan(yfb[648:708]); yfs=np.interp(X,np.arange(648,708)[okf],yfb[648:708][okf]); yfs=_g1d(yfs,2.0)
covf=np.clip(yy-(yfs-3.5)[None,:]+0.5,0,1)*(yy<yfs[None,:]+1)*(xx>=646)*(xx<=712)*(yy<2338)
covf=cv2.GaussianBlur(covf.astype(np.float32),(0,0),0.6)*((xx>=646)&(xx<=712)&(yy<2338))
covf*=1-sm(698,712,xx)
# Y-strap marks (bare): strap pixels on foot skin, not on the footbeds
farreg=(yy<nd[None,:]-1.0)&(xx>=690)&(xx<=800)&(yy<2306)
nearstrap=ffb&nearreg&(yy<ft[None,:]-3)&(xx>=704)
farstrap=ffb&farreg
strap=(nearstrap|farstrap)&(skb>0.45)
strap=cv2.morphologyEx(strap.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(strap,8)
strap=np.isin(lab,[i for i in range(1,n) if st[i,4]>40])
print('strap comps',[(int(st[i,0]),int(st[i,1]),int(st[i,2]),int(st[i,3]),int(st[i,4])) for i in range(1,n) if st[i,4]>40])
strapS=np.clip(cv2.GaussianBlur(strap.astype(np.float32),(0,0),0.7),0,1)
PINK=np.array([0.99,0.96,0.965],np.float32)
def paint(img,sk,cvr,pink=True):
    p=pale_of(img)*(PINK if pink else 1.0)
    w=(cvr*np.clip((sk-0.3)/0.4,0,1))[...,None]
    return img*(1-w)+p*w
# ---- bare ----
B=paint(Tb,skb,np.maximum(cov,covf))
B=paint(B,skinness(Tb),strapS*(1-np.maximum(cov,covf)),pink=False)   # no double paling where the strap mark meets the sole band
save(B,'w/Rb.png')
# ---- clothed: first take the old (stair-stepped) v12 sole band back to tan, then paint the new band ----
C=Tc.copy()
tanpx=(skc>0.8)&(C[...,1]<172)&(Lc>100)
old=nearreg&(yy>=yt[None,:]-24)&(yy<ft[None,:]+2)&(C[...,1]>=172)&(skc>0.35)&(Lc>150)&~ffb
c=(tanpx&nearreg&(yy>=yt[None,:]-40)).astype(np.float32)
num=cv2.GaussianBlur(C*c[...,None],(0,0),5); den=cv2.GaussianBlur(c,(0,0),5)[...,None]
ref=num/np.maximum(den,1e-4)
wo=np.clip(cv2.GaussianBlur(old.astype(np.float32),(0,0),0.8)*1.3,0,1)*nearreg
C=C*(1-wo[...,None])+ref*wo[...,None]
# (heel back, next to the rim band: shading-preserving paint, as the clean rebuild would cut into the rim)
reg=(nearreg&(yy>=yt[None,:]-6)&~cv2.dilate(ffb.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(skinness(C)>0.5)).astype(np.float32)
Cm=np.stack([cv2.medianBlur(np.clip(C[...,k],0,255).astype(np.uint8),5) for k in range(3)],-1).astype(np.float32)
Cm=cv2.GaussianBlur(Cm,(0,0),0.8)
wr=cv2.GaussianBlur(reg,(0,0),0.8)[...,None]
Cprev=paint(C*(1-wr)+Cm*wr,skinness(C*(1-wr)+Cm*wr),cov)
dark=(lum(C)<70).astype(np.uint8)
dd=cv2.distanceTransform(1-dark,cv2.DIST_L2,3)
prot=((xx>=940)&(yy<2354)&(dd<7.5)).astype(np.float32)
prot=cv2.GaussianBlur(prot,(0,0),1.0)[...,None]
# new band: rebuild the skin in the band zone from a clean tan reference (no old dither left),
# keep ink pixels (sole line, toe creases) and their antialiasing as drawn
PINKc=np.array([0.99,0.96,0.965],np.float32)
clean=ref*(1-cov[...,None])+pale_of(ref)*PINKc*cov[...,None]
Lcl=lum(clean); LC=lum(C)
kraw=np.clip((Lcl-LC)/np.maximum(Lcl-20,1),0,1)
m=np.clip((kraw-0.10)/0.22,0,1); m=m*m*(3-2*m)
skg=np.clip((skinness(C)-0.25)/0.35,0,1)
blu=(C[...,2]>C[...,0]-25)
skg=skg*(1-cv2.dilate(blu.astype(np.uint8),np.ones((3,3),np.uint8)))
zone=(nearreg&(yy>=yt[None,:]-3)&(yy<ft[None,:]+3)).astype(np.float32)
zone=cv2.GaussianBlur(zone,(0,0),0.6)
w=(zone*(1-m)*skg)[...,None]
C=C*(1-w)+clean*w
C=C*(1-prot)+Cprev*prot
save(C,'w/Rc.png')
vis=Tb.copy()
for m,cl in [(cov,(255,0,255)),(covf,(0,255,255)),(strapS,(255,255,0))]:
    vis=vis*(1-0.5*m[...,None])+np.array(cl)*0.5*m[...,None]
save(vis,'w/feet_vis.png')
