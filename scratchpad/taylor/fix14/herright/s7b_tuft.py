# s7b: bare mons in profile. (1) clean the wedge between the groin crease and the front contour (scratchy
# strands + whitish haze removed, skin kept), (2) the front contour redrawn crisp with one clean rim band and a
# clean background outside (no light halo), the groin crease's lower end redrawn into a clean junction,
# (3) the thigh-front rim band tapers in at the groin instead of starting as a block.
# (the tuft itself is drawn in s7c)
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
import reink as RK
B0=load('w/s7a_B.png').astype(np.float32); C=load('w/s7a_C.png').astype(np.float32)
B=B0.copy()
ct=np.array([[1016,995.0],[1020,994.5],[1032,992.6],[1044,990.4],[1056,988.6],[1068,986.3],[1080,985.0],[1092,983.6],
             [1104,982.7],[1116,981.9],[1128,980.4],[1140,978.6],[1152,976.5],[1164,974.0],[1176,971.6],[1188,971.0],
             [1199,971.18],[1206,971.66]])
cr=np.array([[1080,950],[1092,953],[1104,956],[1116,959],[1128,961],[1140,964],[1152,966],[1164,967.8],[1174,970.2]])
ys=np.arange(1024,1186)
xct=np.interp(ys,ct[:,0],ct[:,1]); xcr=np.interp(ys,cr[:,0],cr[:,1])
# 1. clean wedge
L=lum(B)
R=np.zeros(L.shape,bool)
for i,y in enumerate(ys):
    a=int(np.ceil(xcr[i]+2.5)) if y>=1084 else int(xct[i]-24)
    b=int(np.floor(xct[i]-1.0))
    if b-a>=3: R[y,a:b]=True
med=cv2.medianBlur(np.clip(B,0,255).astype(np.uint8),7).astype(np.float32)
sm=cv2.GaussianBlur(med,(0,0),1.2)
B[R]=sm[R]
S2=B.max(2)-B.min(2); L2=lum(B)
haze=R&(S2<56)
B=fill_masked(B,haze.astype(np.float32),(R&~haze)|((~R)&(S2>=56)&(L2>150)),sig=4.0,feather=0)
print('wedge px',R.sum(),'haze px',haze.sum())
pre=B.copy()
# 2. contour reink with a clean rim band
ctrl=[(float(np.interp(y,ct[:,0],ct[:,1])),float(y)) for y in list(range(1016,1200,10))+[1206]]
B=RK.reink(np.clip(B,0,255).astype(np.uint8),ctrl,R=4,thr=110,csig=4.0,wsig=12,width=None,wmin=2.9,wmax=3.5,
           out='bg',K=4,endfade=6,inner_pt=(960,1110),rimw=3.2,bandw=8.0,rimstep=True,RIM=(200,193,199)).astype(np.float32)
# keep everything left of the crease (+1.5 px) as it was (the rebuild band must not eat the crease or the thigh)
yy,xx=np.mgrid[0:B.shape[0],0:B.shape[1]]
xcr_full=np.interp(yy[:,0],cr[:,0],cr[:,1])
left=(xx<xcr_full[:,None]+1.5)&(yy>=1084)&(yy<=1200)
B[left]=pre[left]
# crease lower end: one clean tapered stroke merging into the contour
pts=[(959,1116),(961,1128),(964,1140),(966,1152),(967.8,1164),(970.4,1175)]
cv_=np.asarray(catmull(pts,n=20),np.float32)
for k in range(len(cv_)):
    pass
crv=resample(cv_,0.25)
wid=np.interp(np.linspace(0,1,len(crv)),[0,0.6,1],[3.0,2.8,2.4])
# render as AA stroke (distance to polyline)
x0,x1=int(crv[:,0].min()-4),int(crv[:,0].max()+5); y0,y1=int(crv[:,1].min()-4),int(crv[:,1].max()+5)
gy,gx=np.mgrid[y0:y1,x0:x1]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
d=np.sqrt(((P[:,None,:]-crv[None,:,:])**2).sum(-1)); j=d.argmin(1); dm=d[np.arange(len(P)),j]
cov=np.clip(wid[j]/2+0.5-dm,0,1)
# fade in at the top end so it joins the existing crease
cov*=np.clip(j/40.0,0,1)
cov=cov.reshape(y1-y0,x1-x0)
sub=B[y0:y1,x0:x1]; B[y0:y1,x0:x1]=cov[...,None]*INK+(1-cov[...,None])*sub
# 2b. dark smudges left in the narrow bottom of the wedge (between the new crease stroke and the rim)
Lb=lum(B); M=np.zeros(Lb.shape,np.float32); V=np.zeros(Lb.shape,bool)
for y in range(1120,1178):
    a=float(np.interp(y,cr[:,0],cr[:,1]))+2.2; b=float(np.interp(y,ct[:,0],ct[:,1]))-1.6-3.2
    if b<=a: continue
    seg=np.arange(int(np.ceil(a)),int(np.floor(b))+1)
    ref=np.median(Lb[y-12:y-6,seg[0]:seg[-1]+1]) if len(seg) else 0
    for x in seg:
        if Lb[y,x]<ref-18: M[y,x]=1
        else: V[y,x]=True
print('wedge smudge px',int(M.sum()))
B=fill_masked(B,M,V,sig=2.0,feather=0)
# 3. thigh-front rim taper (rows 1176-1226): repaint the strip inside the line as skin (tan-equivalent fill +
#    the s5b tan line) with a rim band that grows from nothing at the groin junction
g=np.load('w/s6a_geom.npy')
def cen(y):
    if y>=1199: return float(g[list(g[:,0]).index(y),1])
    return float(np.interp(y,ct[:,0],ct[:,1]))
PAv=np.array(PA,np.float32); PBv=np.array(PB,np.float32)
X0,Y0,X1,Y1=925,1150,990,1250
sub=B[Y0:Y1,X0:X1].copy(); Ls=lum(sub); Ss=sub.max(2)-sub.min(2)
gr=sub[...,1]/np.maximum(sub[...,0],1)
skin=(Ls>110)&(Ss>=45)
pale=skin&(gr>0.775)
T=np.where(pale[...,None],(sub-PBv)/PAv,sub)
Q=np.zeros(Ls.shape,np.float32)
for y in range(1176,1240):
    e=cen(y)-1.75
    for x in range(int(np.floor(e-9)),int(np.ceil(e))):
        Q[y-Y0,x-X0]=1
Tf=fill_masked(T,Q,skin&(Q<0.5),sig=3.0,feather=0)
ctrl5=[(890,1126),(905,1137),(920,1150),(935,1166),(950,1186),(960,1201),(968,1214),(976,1228)]
cur5=np.asarray(catmull(ctrl5,n=40),np.float32)
rimc=np.median(B[1232:1246,:,:][np.abs(np.arange(B.shape[1])[None,:]-np.array([cen(y)-3.5 for y in range(1232,1246)])[:,None])<1.0],axis=0)
print('rim colour',rimc)
for y in range(1176,1240):
    e=cen(y)-1.75
    allow=6.0*np.clip((y-1184)/40.0,0,1)**1.2
    Tl=float(np.interp(np.clip(np.arange(X0,X1),cur5[0,0],cur5[-1,0]),cur5[:,0],cur5[:,1])[int(round(e))-X0])
    for x in range(int(np.floor(e-9)),int(np.ceil(e))):
        dist=e-(x+0.5)
        if dist<-0.5: continue
        t=Tf[y-Y0,x-X0]
        tl=float(np.interp(x,cur5[:,0],cur5[:,1]))
        f=np.clip((tl-y)/1.5+0.5,0,1)
        skc=(1-f)*t+f*(t*PAv+PBv)
        k=np.clip(dist-allow+0.5,0,1)                # 1 = skin, 0 = rim
        col=k*skc+(1-k)*rimc
        wy=min(1.0,(y-1175)/3.0,(1240-y)/10.0)
        cov_line=np.clip(0.5-dist,0,1)              # the px that holds the line's inner AA
        B[y,x]=wy*((1-cov_line)*col+cov_line*B[y,x])+(1-wy)*B[y,x]
save(np.clip(B,0,255).astype(np.uint8),'w/s7b_B.png'); save(np.clip(C,0,255).astype(np.uint8),'w/s7b_C.png')
