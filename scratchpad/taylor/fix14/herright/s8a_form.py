# s8a: covered skin keeps its form (DECISIONS C, spec 8b), hips and buttock.
# The hip box was rebased on mirrored her-left v13 (to drop v13's pale-gated smudges), which left the untanned hip
# and buttock skin as a flat beige panel. Here one continuous shading field is built for the body skin:
#   - a form model: the buttock as a rounded mass lit from the front/top (light side, core shadow toward the back
#     and the under-curve, the rim light stays in the rim band), a soft hip highlight, the belly front turning away,
#     and the soft shadow beside the groin crease;
#   - matched to the shading the tan skin already has right at every tan line (the tan side's own core shadow is
#     measured and carried across into the untanned skin), so shadows cross the tan line continuously and only the
#     base tone steps there.
# It is applied multiplicatively to the untanned skin only (the tan side already carries the same shading), away
# from outlines (rim band kept). The clothed image gets the identical change on the skin it shares with the bare.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
B=load('w/s7d_B.png'); C=load('w/s7d_C.png')
X0,Y0,X1,Y1=626,935,1004,1325
L=lum(B); S=sat(B)
ink=(L<120)
bg=bgmask(B)
cand=(~ink)&(~bg)
sub=np.zeros_like(cand); sub[Y0:Y1,X0:X1]=cand[Y0:Y1,X0:X1]
n,lab=cv2.connectedComponents(sub.astype(np.uint8),connectivity=4)
seeds=[(850,1050),(680,1100),(700,1180),(900,1250),(950,1000)]
ids=set(lab[y,x] for x,y in seeds)-{0}
body=np.isin(lab,list(ids))
hand=lab==lab[1160,775]
print('components',ids,'hand id',lab[1160,775],'hand in body?',lab[1160,775] in ids)
body&=~hand
GR=B[...,1]/np.maximum(B[...,0],1)
GRm=cv2.medianBlur(np.clip(GR*200,0,255).astype(np.uint8),3).astype(np.float32)/200
f=np.clip((GRm-0.735)/0.065,0,1)*body                       # untanned coverage
dl=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,5)
rimz=np.clip((dl-4.0)/5.0,0,1)                               # keep the rim band and line AA
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ---- form model (relative luminance, 1 = lit) ----
cx,cy,rx,ry=712.0,1122.0,80.0,140.0
u=(xx-cx)/rx; v=(yy-cy)/ry; rr=u*u+v*v
nz=np.sqrt(np.clip(1-rr,0,1))
l=np.array([0.42,-0.50,0.76]); l=l/np.linalg.norm(l)
lam=np.clip(u*l[0]+v*l[1]+nz*l[2],0,1)
sh_b=0.76+0.26*lam
wb=np.clip((1.25-rr)/0.35,0,1)
form=1.0*(1-wb)+sh_b*wb
form*=1+0.04*np.exp(-(((xx-845)/70)**2+((yy-1040)/45)**2))       # hip highlight
form*=1-0.10*np.clip((xx-925)/55,0,1)**1.5*(yy<1185)
form*=1-0.04*np.exp(-(((xx-915)/45)**2+((yy-1150)/30)**2))       # lower belly turns down into the groin              # belly / lower front turns away
cr=np.array([[1080,950],[1092,953],[1104,956],[1116,959],[1128,961],[1140,964],[1152,966],[1164,967.8],[1174,970.2]])
xcr=np.interp(yy[:,0],cr[:,0],cr[:,1])[:,None]
dcr=xcr-xx; inc=(yy>=1078)&(yy<=1180)
form*=1-0.06*np.exp(-np.clip(dcr,0,None)/6.0)*(dcr>-1)*inc            # shadow beside the groin crease (thigh side)
# ---- what the tan skin already has at the tan lines ----
tanpx=body&(f<0.02)&(dl>5)
LT0=np.percentile(L[tanpx&(yy>Y0)&(yy<Y1)],90)
sig_t=L/LT0
pale=body&(f>0.98)&(dl>5)
LP0=np.percentile(L[pale],90)
print('lit tan %.1f  lit pale %.1f'%(LT0,LP0))
tanb=(body&(f<0.5)).astype(np.uint8); paleb=(body&(f>=0.5)).astype(np.uint8)
dpale=cv2.distanceTransform(1-tanb,cv2.DIST_L2,5)      # distance from the tan skin (into the pale)
dtan=cv2.distanceTransform(1-paleb,cv2.DIST_L2,5)
near_t=tanpx&(dtan<12)
delta=(sig_t-form)*near_t
dfill=np.zeros((H,W),np.float32); conf=np.zeros((H,W),np.float32)
for sg in [24,12,6]:      # coarse to fine: finer scales override where they have support
    num=cv2.GaussianBlur(delta,(0,0),sg); den=cv2.GaussianBlur(near_t.astype(np.float32),(0,0),sg)
    d1=num/np.maximum(den,1e-4); c1=np.clip(den/0.04,0,1)
    dfill=dfill*(1-c1)+d1*c1; conf=np.maximum(conf,c1)
target=form+dfill*conf*np.exp(-dpale/28.0)
# current low-frequency shading of the pale skin (flat), removed and replaced by the target
pv=(pale).astype(np.float32)
Lmed=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),9).astype(np.float32)   # freckle dots do not count
cur=cv2.GaussianBlur(Lmed*pv,(0,0),12)/np.maximum(cv2.GaussianBlur(pv,(0,0),12),1e-3)/LP0
cur=np.where(np.isfinite(cur)&(cur>0.5),cur,1.0)
g=np.clip(target/cur,0.74,1.03)
g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.5)
w=f*rimz
K=np.array([0.80,1.0,1.18],np.float32)
fac=np.exp(np.log(g)[...,None]*K*w[...,None])
B2=B*fac
same=np.abs(C-B).max(-1)<2.0
C2=C.copy(); C2[same]=(C*fac)[same]
save(B2,'w/s8a_B.png'); save(C2,'w/s8a_C.png')
np.save('w/s8a_g.npy',(g*w+(1-w)).astype(np.float16))
gv=np.clip(128+(np.log(g)*w)/0.25*127,0,255)
save(np.concatenate([B[Y0:Y1,X0:X1],B2[Y0:Y1,X0:X1],np.repeat(gv[Y0:Y1,X0:X1,None],3,2)],1),'v/s8a.png')
for y in range(960,1300,20):
    print(y,' '.join('%3d'%lum(B2)[y,x] for x in range(640,1000,20)))
for (x,y) in [(680,1100),(660,1140),(700,1060),(850,1040),(950,1100),(700,1200),(820,980)]:
    print((x,y),'f %.2f rimz %.2f form %.3f dfill %.3f conf %.2f dpale %.1f target %.3f cur %.3f g %.3f lab %d'%(f[y,x],rimz[y,x],form[y,x],dfill[y,x],conf[y,x],dpale[y,x],target[y,x],cur[y,x],g[y,x],lab[y,x]))
