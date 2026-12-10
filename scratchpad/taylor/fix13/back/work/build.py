from common import *
from masks import garment_masks
from pale import apply_pale
from applyfrk import apply_freckles
import sys
A=load('A2.png'); Q=load('Qa2.png'); bgA=bgimg()
g,al=garment_masks()
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
figA=~bgmask(A); figQ=~bgmask(Q)
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------------- hair overlay (from A) for the top half ----------------
R,G_,B=A[...,0],A[...,1],A[...,2]; rb=R-B; ratio=(R-G_)/(np.abs(rb)+1e-3); l=A.mean(2)
hairfill=((ratio<0.555)&(rb>15)&(l>100))|((l>215)&(np.abs(R-G_)<30)&(rb<60)&(rb>-5))
top=yy<930
hairfill&=top&~(al>0.3)
armx=poly([(590,560),(684,585),(680,660),(585,660)])|poly([(1000,560),(1085,560),(1090,660),(1010,660)])
hairfill&=~armx
hairfill&=~((yy>590)&((xx>1062)|(xx<615)))   # arm highlights are not hair
icy=(l>185)&(B>=R-6)&((A.max(2)-A.min(2))<48)&(yy<600)&~(al>0.3)&~armx&figA
icy&=cv2.dilate(hairfill.astype(np.uint8),np.ones((9,9),np.uint8))>0
hairfill|=icy
n,lab,st,_=cv2.connectedComponentsWithStats(hairfill.astype(np.uint8),connectivity=8)
keep=np.zeros(n,bool); keep[1:]=st[1:,4]>60; hairfill=keep[lab]
ink=(l<110)&top&~armx&~(al>0.3)
hairreg=hairfill|(ink&(cv2.dilate(hairfill.astype(np.uint8),np.ones((9,9),np.uint8))>0))
hairreg=cv2.morphologyEx(hairreg.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0
inv=(~hairreg).astype(np.uint8); n2,lab2,st2,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
holes=np.zeros(n2,bool); holes[1:]=st2[1:,4]<40; hairreg|=holes[lab2]
hs=cv2.GaussianBlur(hairreg.astype(np.float32),(0,0),1.2)>0.5
inkA=(l<125)&top&~(al>0.3)&~armx
for _ in range(2): hs=hs|((cv2.dilate(hs.astype(np.uint8),np.ones((3,3),np.uint8))>0)&inkA)
hs&=top
skA0=((R-G_)/(np.abs(rb)+1e-3)>0.55)&(rb>40)
for _ in range(3):
    nr=cv2.dilate(hs.astype(np.uint8),np.ones((7,7),np.uint8))>0
    hs=hs|(nr&(al<0.3)&~skA0&figA&(yy>430)&(yy<640)&~armx)
inv=(~hs).astype(np.uint8); n3,lab3,st3,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
h3=np.zeros(n3,bool); h3[1:]=st3[1:,4]<60; hs|=h3[lab3]&top
# remove slivers of hs that lie beyond the hair outline (A's shirt-edge pixels between the outline and the clothes alpha)
inkA2=l<95
core=(hs&~inkA2).astype(np.uint8)
n4,lab4,st4,_=cv2.connectedComponentsWithStats(core,connectivity=4)
big4=np.zeros(n4,bool); big4[1:]=st4[1:,4]>400
corek=big4[lab4]
sl=(core>0)&~corek&(yy>380)&(yy<720)
hs=hs&~sl
hs=hs&~(inkA2&~(cv2.dilate(corek.astype(np.uint8),np.ones((5,5),np.uint8))>0)&(yy>380)&(yy<720))
# hair strand beside her-left upper arm (y 570-664): the arm exclusion cut it off about 10 px short of its outline
for y_ in range(570,665):
    satA=A[y_,655:692].max(1)-A[y_,655:692].min(1)
    xd=np.nonzero((l[y_,655:692]<80)&(satA<45))[0]
    if len(xd)==0: continue
    xr=655+xd[-1]
    xh=np.nonzero(hs[y_,xr+1:xr+18])[0]
    if len(xh)==0: continue
    hs[y_,xr-2:xr+1+xh[0]]=True
# same on her right arm (hair to the left of the arm outline), y 572-666
for y_ in range(572,667):
    hx_=np.nonzero(hs[y_,980:1040])[0]
    if len(hx_)==0: continue
    xl_=980+hx_.max()
    satA=A[y_,xl_+1:xl_+20].max(1)-A[y_,xl_+1:xl_+20].min(1)
    xd=np.nonzero((l[y_,xl_+1:xl_+20]<80)&(satA<45))[0]
    if len(xd)==0: continue
    x0_=xl_+1+xd[0]
    # extend through the ink run
    x1_=x0_
    while x1_<x0_+4 and l[y_,x1_+1]<80 and (A[y_,x1_+1].max()-A[y_,x1_+1].min())<45: x1_+=1
    hs[y_,xl_:x1_+1]=True
_sub=hs[570:670,985:1040].astype(np.uint8)
hs[570:670,985:1040]|=cv2.morphologyEx(_sub,cv2.MORPH_CLOSE,np.ones((7,1),np.uint8))>0
_sub=hs[566:670,652:695].astype(np.uint8)
hs[566:670,652:695]|=cv2.morphologyEx(_sub,cv2.MORPH_CLOSE,np.ones((7,1),np.uint8))>0
ahair=cv2.GaussianBlur(hs.astype(np.float32),(0,0),0.55)
hairreg=hs
lq=Q.mean(2)
# Q pixels that are hair / rim / ink inside the body where A has no hair -> inpaint with Q skin
Rq,Gq,Bq=Q[...,0],Q[...,1],Q[...,2]; rq=Rq-Bq; ratq=(Rq-Gq)/(np.abs(rq)+1e-3)
qskin=(ratq>0.55)&(rq>30)
skA=(ratio>0.55)&(rb>40)
bgQ=bgmask(Q); bgA_=~figA
ring=(cv2.dilate(hs.astype(np.uint8),np.ones((11,11),np.uint8))>0)&~hs&top
bad=ring&~qskin&~bgQ&~bgA_
qhair=((ratq<0.5)&(rq>15)&(lq>100))
bad|=qhair&top&(cv2.dilate(skA.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~(cv2.dilate(hs.astype(np.uint8),np.ones((5,5),np.uint8))>0)
Ls=cv2.GaussianBlur(lq*qskin,(0,0),6)/np.maximum(cv2.GaussianBlur(qskin.astype(np.float32),(0,0),6),1e-3)
ring6=(cv2.dilate(hs.astype(np.uint8),np.ones((9,9),np.uint8))>0)&~hs&(yy<700)&(al>0.3)
bad|=ring6&((lq<Ls-22)|(rq<35))&~bgQ
bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8))>0
bad&=~hs
Qf=Q.copy()
np.save('bad.npy',bad)
if bad.any(): Qf=cv2.inpaint(np.clip(Q,0,255).astype(np.uint8),bad.astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)
# on the bare shoulders next to the hair, fill from skin pixels only (Telea pulls in hair rim and ink greys)
sk_ok=(qskin&~bad&~bgQ).astype(np.float32)
fillS=np.stack([cv2.GaussianBlur(Q[...,i]*sk_ok,(0,0),2.5) for i in range(3)],-1)/np.maximum(cv2.GaussianBlur(sk_ok,(0,0),2.5),1e-3)[...,None]
rb6=bad&(cv2.dilate(ring6.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(cv2.GaussianBlur(sk_ok,(0,0),2.5)>0.05)
ring4=(cv2.dilate(hs.astype(np.uint8),np.ones((11,11),np.uint8))>0)&~hs&(yy<700)&(al>0.3)&~bgQ
rb6|=ring4&(np.abs(Q.mean(2)-fillS.mean(2))>12)&(cv2.GaussianBlur(sk_ok,(0,0),2.5)>0.05)
Qf[rb6]=fillS[rb6]
Qh=Qf*(1-ahair[...,None])+A*ahair[...,None]
# hair outline where the hair used to lie over the shirt (shirt ink is gone in the bare body)
from strokes import tapered_stroke
shirtzone=(al>0.3)&~hs
adj=cv2.dilate(shirtzone.astype(np.uint8),np.ones((13,13),np.uint8))>0
adj&=~(poly([(668,395),(726,395),(726,456),(668,456)])|poly([(946,395),(1004,395),(1004,456),(946,456)]))
hsb=(cv2.GaussianBlur(hs.astype(np.float32),(0,0),1.0)>0.5).astype(np.uint8)
cnts,_=cv2.findContours(hsb,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
a_ol=np.zeros((H,W),np.float32)
def gs1(v,sig):
    k=int(3*sig); g_=np.exp(-0.5*(np.arange(-k,k+1)/sig)**2); g_/=g_.sum()
    return np.convolve(np.pad(v,k,mode='edge'),g_,mode='valid')
for c in cnts:
    c=c[:,0,:]
    if len(c)<20: continue
    flag=adj[c[:,1],c[:,0]]&(c[:,1]>400)&(c[:,1]<700)
    # close short gaps so the outline is one stroke, not dashes
    fi=flag.astype(np.uint8)
    fi=cv2.morphologyEx(fi[None,:],cv2.MORPH_CLOSE,np.ones((1,9),np.uint8))[0]>0
    flag=fi
    # runs
    i=0; n_=len(c)
    while i<n_:
        if not flag[i]: i+=1; continue
        j=i
        while j<n_ and flag[j]: j+=1
        if j-i>=12:
            seg=c[i:j].astype(float)
            seg=np.c_[gs1(seg[:,0],2.5),gs1(seg[:,1],2.5)][::3]
            if len(seg)>=3:
                a_ol=np.maximum(a_ol,tapered_stroke([tuple(p_) for p_ in seg],0.8,0.8,wmid=2.8))
        i=j
Qh0=Qh.copy()
Qh=Qh*(1-a_ol[...,None])+INK*a_ol[...,None]
np.save('dbg_aol.npy',a_ol.astype(np.float16)); np.save('dbg_hs.npy',hs); np.save('dbg_adj.npy',adj)
Image.fromarray((np.clip(ahair,0,1)*255).astype(np.uint8)).save('ahair_build.png')
# ---------------- zones ----------------
ZT=poly([(630,826),(1015,826),(1060,940),(1108,1040),(1112,1360),(548,1360),(552,1040),(600,940)])
wT=feather(ZT,2.0)*sm(1350,1290,yy)
# sleeves: hem curve per sleeve
sh=g['shirt']
def hem_curve(mask,x0,x1):
    hx=np.full(W,np.nan)
    for x in range(x0,x1):
        c=np.where(mask[:,x])[0]
        if len(c): hx[x]=c.max()
    return hx
armzone=np.zeros((H,W),np.float32)
hemy=np.full(W,np.nan)
for (x0,x1) in [(585,725),(960,1090)]:
    hx=hem_curve(sh,x0,x1)
    ok=~np.isnan(hx[x0:x1]); xs=np.arange(x0,x1)
    hemy[x0:x1]=np.interp(xs,xs[ok],hx[x0:x1][ok])
    for x in range(x0,x1):
        armzone[:,x]=sm(hemy[x]+50,hemy[x]+34,yy[:,x])*(yy[:,x]>400)
SHZ=(cv2.dilate(sh.astype(np.uint8),np.ones((13,13),np.uint8))>0)
wS=np.maximum(feather(SHZ,1.5),armzone*feather(figA|figQ,1.0))
wS*=(yy<720)
common_w=np.maximum(wT,wS)
S=A*(1-common_w[...,None])+Qh*common_w[...,None]
S0=A*(1-common_w[...,None])+Qh0*common_w[...,None]
# ---------------- pale masks ----------------
P=np.load('P_shorts.npy').astype(np.float32)
Psl=np.zeros((H,W),np.float32)
SB=13.0
for (x0,x1) in [(585,725),(960,1090)]:
    for x in range(x0,x1):
        Psl[:,x]=np.clip(hemy[x]+SB-yy[:,x]+0.5,0,1)*(yy[:,x]>hemy[x]-60)
Psl=np.maximum(Psl,sh.astype(np.float32))
Psl=cv2.GaussianBlur(Psl,(0,0),0.8)
Pc=np.maximum(P,Psl)
S=apply_pale(S,Pc)
S=apply_freckles(S,Pc)
S0=apply_freckles(apply_pale(S0,Pc),Pc)
save(S0,'S_clothedbase.png')
save(S,'S_common.png')
np.save('Pc.npy',Pc.astype(np.float16))
# ---------------- bare-only zones: hands, feet ----------------
gl=g['gloves']; fl=g['flip']
HZ=np.zeros((H,W),bool)
for (x0,x1) in [(380,560),(1110,1300)]:
    sub=np.zeros((H,W),bool); sub[1030:1340,x0:x1]=True
    gm=gl&sub; ys,xs=np.where(gm); ytop=ys.min()
    hz=(cv2.dilate(gm.astype(np.uint8),np.ones((15,15),np.uint8))>0)|((figA|figQ)&sub&(yy>ytop+40))
    HZ|=hz&sub
wH=feather(HZ,1.5)
FZ=(cv2.dilate(fl.astype(np.uint8),np.ones((15,15),np.uint8))>0)|((figA|figQ)&(yy>2290))
wF=feather(FZ,1.5)*sm(2282,2302,yy)
wB=np.maximum(wH,wF)
Bare=S*(1-wB[...,None])+Qh*wB[...,None]
NB=poly([(672,398),(722,398),(722,452),(672,452)])|poly([(950,398),(1000,398),(1000,452),(950,452)])
wN=feather(NB,2.0)
# keep A's hair (and the hair outline) inside the nape boxes; Qnape supplies only the skin under it
prot=cv2.GaussianBlur((cv2.erode(hs.astype(np.uint8),np.ones((7,7),np.uint8))>0).astype(np.float32),(0,0),1.0)
wN=wN*(1-np.clip(prot,0,1))
Qn=load('Qnape.png')
Bare=Bare*(1-wN[...,None])+Qn*wN[...,None]
# pale: gloves (+ thumb to first joint is inside the glove footprint), feet: strap marks + heel cap
Pg=cv2.GaussianBlur(gl.astype(np.float32),(0,0),0.9)
# feet (bare): pale heel cap = sole contact zone, a dome whose visible top matches the clothed image;
# strap marks = where the flip-flop strap arms lie on the forefoot sides (not on the heel, which the clothed image shows tan)
capA=((A[...,1]/np.maximum(A[...,0],1))>0.76)&((A[...,0]-A[...,2])>30)&(A.mean(2)>120)&(yy>2350)&(al<0.5)
figB=~bgmask2(Bare)
Pf=np.zeros((H,W),np.float32)
for (x0,x1,xl,xr) in [(590,790,640,733),(880,1080,916,1014)]:
    sub=capA[:,x0:x1]
    n_,lab_,st_,_=cv2.connectedComponentsWithStats(sub.astype(np.uint8),connectivity=8)
    big=1+np.argmax(st_[1:,4]); cm=lab_==big
    cols=np.where(cm.any(0))[0]
    yt=np.array([np.where(cm[:,c])[0].min() for c in cols],np.float32)
    xs_=(x0+cols).astype(np.float32); xc=(xl+xr)/2.; hw=(xr-xl)/2.
    # dome: y = a + b*((x-xc)/hw)^2, fitted to the clothed cap top, forced to curve down at the heel sides
    Am=np.c_[np.ones_like(xs_),((xs_-xc)/hw)**2]
    a_,b_=np.linalg.lstsq(Am,yt,rcond=None)[0]; b_=max(b_,8.0)
    print('cap dome',round(a_,1),round(b_,1))
    for x in range(x0,x1):
        t=a_+b_*((x-xc)/hw)**2
        Pf[:,x]=np.maximum(Pf[:,x],np.clip(yy[:,x]-t+0.5,0,1))
    armsm=(al>0.5)
    heel=np.zeros((H,W),np.float32); heel[:,xl+1:xr]=1
    for (a,b) in [(x0,xl+8),(xr-8,x1)]:
        pts=[]
        for y in range(2324,2363,4):
            xs=np.nonzero(armsm[y,a:b])[0]
            if len(xs): pts.append(((xs.min()+xs.max())/2.+a,float(y)))
        P_=np.array(pts); d_=P_[-1]-P_[-3]; d_/=np.linalg.norm(d_)
        pts.append(tuple(P_[-1]+d_*14)); pts.append(tuple(P_[-1]+d_*30))
        st_=tapered_stroke(pts,5.0,9.0,wmid=8.0)
        Pf=np.maximum(Pf,st_*(1-heel))
Pf*=(yy>2300)*figB
Pg=np.maximum(Pg,Pf)
np.save('Pg.npy',Pg.astype(np.float16))
Bare=apply_pale(Bare,Pg)
save(Bare,'Bare_raw.png')
np.save('wB.npy',wB.astype(np.float16))
# ---------------- clothed composite ----------------
L=np.array(Image.open('/home/user/kyoko-agent/taylor/bare_v12/back_clothes_layer.png')).astype(np.float32)[...,:3]
A1_=load('A1.png')
Asrc=np.where((yy<475)[...,None],A1_,A)   # the head crop patch tinted the shirt shoulders: keep v12's (de-haloed) shirt there
Gc=np.where((al>0.98)[...,None],Asrc,L)
# what lies under the garment's soft edge must agree with the clothed silhouette (v12):
# (a) where v12 shows background next to a garment, the bare body (from Q) must not peek out -> background
# (b) where v12 shows figure but Q has background (e.g. Q's thigh gap starts higher than the shorts' crotch) -> v12 pixels
bgA1=bgmask2(A1_); bgS0=bgmask2(S0)
nearG=cv2.dilate((al>0.5).astype(np.uint8),np.ones((11,11),np.uint8))>0
ra=nearG&(cv2.dilate(bgA1.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~(al>0.99)&(cv2.erode(bgA1.astype(np.uint8),np.ones((3,3),np.uint8))>0 | bgA1)
rb_=nearG&~bgA1&bgS0&~(al>0.99)
U=S0.copy()
wa=cv2.GaussianBlur((nearG&bgA1).astype(np.float32),(0,0),0.6)*nearG
U=U*(1-wa[...,None])+A1_*wa[...,None]
wb=cv2.GaussianBlur(rb_.astype(np.float32),(0,0),0.6)
U=U*(1-wb[...,None])+A*wb[...,None]
# garment footprint as v12 shows it: the layer alpha plus the garment pixels of A next to it that the alpha misses
Ra,Ga_,Ba_=Asrc[...,0],Asrc[...,1],Asrc[...,2]; la=Asrc.mean(2); rba=Ra-Ba_
skinA_=(rba>35)&((Ra-Ga_)/(np.abs(rba)+1e-3)>0.5)&(Ga_/np.maximum(Ra,1)>0.5)&(la>90)
hairA_=(((Ra-Ga_)/(np.abs(rba)+1e-3)<0.5)&(rba>15)&(la>100))|hs
dom=~skinA_&~hairA_&~bgA1
Gm=(al>0.5)
for _ in range(10):
    Gm=Gm|((cv2.dilate(Gm.astype(np.uint8),np.ones((3,3),np.uint8))>0)&dom)
np.save('Gm.npy',Gm)
near5=cv2.dilate(Gm.astype(np.uint8),np.ones((11,11),np.uint8))>0
wA=cv2.GaussianBlur((near5&(dom|bgA1)&~Gm).astype(np.float32),(0,0),0.5)*near5
U=U*(1-wA[...,None])+A1_*wA[...,None]
wG=np.maximum(cv2.GaussianBlur(Gm.astype(np.float32),(0,0),0.5)*(cv2.dilate(Gm.astype(np.uint8),np.ones((3,3),np.uint8))>0),al*(al>0.98))
Gsrc=Asrc
C=U*(1-wG[...,None])+Gsrc*wG[...,None]
save(C,'C_raw.png')
