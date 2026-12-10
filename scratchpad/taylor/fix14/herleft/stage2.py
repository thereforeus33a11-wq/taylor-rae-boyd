"""v14 stage 2: breast reshape, new pale masks (smooth leg-opening band, smooth crescent, underbust band to the
contour, crisp neckline, glove pale inside the hand only, no mask holes), form-preserving pale map, areola."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
import breast14 as br, fixes14 as fx
os=__import__('os'); os.chdir(F14)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=np.arange(W,dtype=np.float32)
Kc=load('w/Kc1.png'); Kb=load('w/Kb1.png')
A=np.load(F13+'w/garmA.npy').astype(np.float32)
# ---------------- breast ----------------
Kb=br.reshape(Kb)
Kc=br.reshape(Kc,limit=((yy>=612)&(A<0.5)).astype(np.float32))
# clavicle (bare, from the base): crisper
Kb,n=fx.reink(Kb,fx.box(812,462,858,508),gain=1.3,thr=10,core_max=170,min_area=10); print('clavicle reink',n)
Kb=fx.sharpen(Kb,fx.box(812,462,858,508),amount=0.6,sigma=1.0)
# ---------------- masks ----------------
def m01(name): return mask(name)>0.5
shirt=mask('shirt'); glove=mask('glove'); shorts=mask('shorts')
full=np.array(Image.open(F13+'m/shorts_full.png'))>127
band={k:np.array(Image.open(F13+'m/band_'+k+'.png'))>127 for k in ['waist','leg','sleeve','under']}
arm=np.array(Image.open(F13+'m/arm.png'))>127; armL=arm&(yy>700)
def fillholes(m, maxarea=600):
    inv=(~m).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(inv,4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    holes=np.isin(lab,[i for i in range(1,n) if i not in border and st[i,4]<=maxarea])
    return m|holes
def soft(m,s=0.7): return np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),s),0,1)
# leg-opening tan line: 18 px outside the shorts' leg opening, which runs smoothly from the crotch to the side
# hem (under the cuff flap, which lies over the band); then one smooth crescent edge at the back
O=[(682,1204),(690,1194),(700,1181),(710,1168),(720,1156),(730,1144),(740,1133),(750,1123),(760,1114),(770,1108),
   (780,1104),(790,1100),(800,1097),(810,1095),(820,1093.5),(830,1092),(840,1091)]
oc=catmull(O,20); tg=np.gradient(oc,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
nrm=np.stack([-tg[:,1],tg[:,0]],1); nrm*=np.sign(nrm[:,1:2]+1e-9)
off=oc+18.0*nrm
Tx,Ty=off[:,0],off[:,1]; o_=np.argsort(Tx); Tx,Ty=Tx[o_],Ty[o_]
CR=[(940,1141.5),(948,1143),(965,1150),(985,1167),(1000,1186),(1012,1200),(1022,1210),(1032,1218),(1042,1225)]
crc=catmull(CR,20)
# bridge under the hand (hidden there): smooth cubic from the hip curve to the crescent
xb=np.arange(842,941,dtype=np.float32)
y0b=np.interp(841,Tx,Ty); s0=(np.interp(841,Tx,Ty)-np.interp(836,Tx,Ty))/5.0
y1b=1141.5; s1=(1143-1141.5)/8.0
t=(xb-841)/(940-841); hh=940-841
yb=(2*t**3-3*t**2+1)*y0b+(t**3-2*t**2+t)*hh*s0+(-2*t**3+3*t**2)*y1b+(t**3-t**2)*hh*s1
LBx=np.concatenate([Tx[Tx<=841],xb,crc[:,0][crc[:,0]>=941]]); LBy=np.concatenate([Ty[Tx<=841],yb,crc[:,1][crc[:,0]>=941]])
o_=np.argsort(LBx); LBx,LBy=LBx[o_],LBy[o_]
LB=np.interp(X,LBx,LBy)
print('tan line', [(x,round(float(LB[x]),1)) for x in (690,720,745,760,780,800,835,880,940,965,1000,1020)])
hipbox=(yy>=1040)&(yy<=1260)&(xx>=640)&(xx<=1045)
hip=hipbox&(yy<LB[None,:]-0.0)
# underbust band: from the hem to 9 px below it, parallel, up to the breast contour
gle=np.full(W,np.nan)
for x in range(652,852):
    c=np.nonzero(A[580:690,x]>0.5)[0]
    if len(c): gle[x]=580+c.max()
xs=np.arange(652,852); ok=~np.isnan(gle[652:852])
co=np.polyfit(xs[ok],gle[652:852][ok],4); G=np.polyval(co,X)
U=G+9.5
under=(yy>=G[None,:]-4)&(yy<U[None,:])&(xx>=648)&(xx<=850)
chestbox=(yy>=596)&(yy<=690)&(xx>=645)&(xx<=850)
# neckline: tan line at the collar's skin edge (crisp)
L=lum(Kc); skc=skinness(Kc)
N=np.full(W,np.nan)
for x in range(744,918):
    col=skc[420:540,x]>0.45
    r=np.nonzero(col)[0]
    if not len(r): continue
    runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)
    N[x]=420+runs[-1][-1]+1
okn=~np.isnan(N[744:918]); xn=np.arange(744,918)
Nf=np.interp(X,xn[okn],N[744:918][okn]); Nf[744:918]=_g1d(Nf,3.5)[744:918]
print('neckline', [(x,round(float(Nf[x]),1)) for x in range(750,915,20)])
neckbox=(xx>=744)&(xx<=917)&(yy>=420)&(yy<=545)
# glove pale = the bare hand only (no strip on the thigh beside it)
Lb=lum(Kb); handint=np.zeros((H,W),bool)
for y in range(1060,1262):
    r=np.nonzero(Lb[y,812:965]<100)[0]
    if len(r)<2: continue
    runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)
    a=812+runs[0][0]; b=812+runs[-1][-1]
    handint[y,a:b+1]=True
glovehand=(glove>0.5)&handint
# waist band top edge at the front: sub-pixel (smoothed) edge instead of the 1 px mask staircase
wb=band['waist']; topw=np.full(W,np.nan)
for x in range(666,872):
    r=np.nonzero(wb[:,x])[0]
    if len(r): topw[x]=r[0]
xw=np.arange(666,872); okw=~np.isnan(topw[666:872])
TS=np.interp(X,xw[okw],topw[666:872][okw]); TS[666:872]=_g1d(TS,3.0)[666:872]
covw=np.clip(yy+1-TS[None,:],0,1)
zonew=(xx>=666)&(xx<872)&(np.abs(yy+0.5-TS[None,:])<3.0)
# ---- clothed ----
bands_c=(band['waist']&~armL)|band['sleeve']
Pc_m=(bands_c|(hip&~armL&(yy>=1040)))
Pc_m=(Pc_m&~chestbox)|((band['under']|under)&chestbox&(yy<U[None,:]))
Pc_m=fillholes(Pc_m)
Pc=soft(Pc_m)
Pc=np.where(zonew&~armL,covw,Pc)
# ---- bare ----
ptsb=line_center(Kb,575,712,824,858,thr=90); cob=np.polyfit(ptsb[:,1],ptsb[:,0],2)
armfront_b=(yy>=597)&(yy<712)&(xx>=np.polyval(cob,yy)+1.0)
shirt_b=(shirt>0.5)&~armfront_b
Pb_m=((band['waist']|band['sleeve']|band['under']|full|(shorts>0.5))&~armL)|shirt_b
Pb_m=(Pb_m&~hipbox)|(hip&~armL)
Pb_m=(Pb_m&~chestbox)|(Pb_m&chestbox&(yy<U[None,:]))|(under&~armfront_b)
Pb_m=(Pb_m&~neckbox)|(neckbox&(yy>=Nf[None,:]))
Pb_m=Pb_m|glovehand
Pb_m=fillholes(Pb_m)
Pb=soft(Pb_m)
Pb=np.where(zonew&~armL,covw,Pb)
np.save('w/Pc14.npy',Pc.astype(np.float16)); np.save('w/Pb14.npy',Pb.astype(np.float16))
# ---------------- form-preserving pale map ----------------
GAIN=1.22
def palemap(K,P):
    sk=skinness(K)
    sm=(sk>0.5).astype(np.float32)
    S=cv2.GaussianBlur(K*sm[...,None],(0,0),14)/np.maximum(cv2.GaussianBlur(sm,(0,0),14),1e-3)[...,None]
    extra=(GAIN-PA)*(K-S)*np.clip((sk-0.5)/0.3,0,1)[...,None]
    w=(P*sk)[...,None]
    return K+w*(pale_of(K)+extra-K)
Kc2=palemap(Kc,Pc); Kb2=palemap(Kb,Pb)
Kb2=br.paint_areola(Kb2)
save(Kc2,'w/Kc2.png'); save(Kb2,'w/Kb2.png')
np.save('w/LB.npy',LB); np.save('w/U.npy',U); np.save('w/Nf.npy',Nf)
print('stage2 ok')
