# t02 (v4): inner contours = branch flowing into the inner-thigh line; folds end on it (T); round arch for the gap top.
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from strokes import catmull, render, nearest, arclen
from scipy.signal import savgol_filter
from scipy.interpolate import UnivariateSpline
D=sys.path[0]+'/..'
P=json.load(open(sys.argv[1])) if len(sys.argv)>1 else {}
B=L(D+'/stages2/B_t01.png'); C=L(D+'/stages2/C_t01.png')
c=828.5; BGc=np.array([203,202,202.]); INK=(20,11,14)
X0,X1,Y0,Y1=630,1030,1192,1384
yy,xx=np.mgrid[0:H,0:W]
win=np.zeros((H,W),bool); win[Y0:Y1,X0:X1]=True
def mir(pts): return [(2*c-x,y) for x,y in pts]
def at_y(path,y,lo=None):
    i=np.argmin(np.abs(path[:,1]-y)+(0 if lo is None else 1e3*(path[:,1]<lo))); return i
# ---- inner contour (left): fork -> branch -> thigh line ----
tb=trace_rows(B,range(1207,1228),826.5,half=3,thr=120); tbr=trace_rows(B,range(1207,1228),830.5,half=3,thr=120)
bx=savgol_filter(0.5*(tb[:,0]+2*c-tbr[:,0]),9,2); by=tb[:,1]
branch=[(float(x),float(y)) for x,y in zip(bx,by)][::3]
tl=trace_rows(B,range(1246,1400),808,half=4,thr=150); tr=trace_rows(B,range(1246,1400),848,half=4,thr=150)
yv=tl[:,1]; avg=0.5*(tl[:,0]+(2*c-tr[:,0]))
spA=UnivariateSpline(yv,avg,k=3,s=len(yv)*P.get('sm',0.08))
spLo=UnivariateSpline(yv,tl[:,0],k=3,s=len(yv)*0.05); spRo=UnivariateSpline(yv,tr[:,0],k=3,s=len(yv)*0.05)
def blendw(y):
    t=np.clip((np.asarray(y)-1318)/30.0,0,1); return t*t*(3-2*t)
ysamp=np.arange(1252,1384,3.0)
thighL=[(float((1-blendw(y))*spA(y)+blendw(y)*spLo(y)),float(y)) for y in ysamp]
thighR=[(float((1-blendw(y))*(2*c-spA(y))+blendw(y)*spRo(y)),float(y)) for y in ysamp]
bend=[tuple(p) for p in P.get('bend',[[811.0,1228.6],[809.3,1231.4],[808.0,1234.6],[807.2,1238.2],[806.9,1242.0],[807.0,1246.5]])]
fork=(c,1203.6)
ptsCL=[fork]+[p for p in branch if p[1]<1227.0]+bend+thighL
pathCL=catmull(ptsCL,10)
ptsCR=[fork]+[p for p in mir(branch) if p[1]<1227.0]+mir(bend)+thighR
pathCR=catmull(ptsCR,10)
def contour_wb(path):
    s=arclen(path); y=path[:,1]
    t=np.clip((y-1252)/(1338-1252),0,1); t=t*t*(3-2*t)
    w=P.get('wtop',2.9)+(P.get('wbot',3.9)-P.get('wtop',2.9))*t
    t2=np.clip((1252-y)/(1252-1230),0,1); w=np.where(y<1252,P.get('wtop',2.9)+(P.get('wmid',2.4)-P.get('wtop',2.9))*t2,w)
    t3=np.clip((1230-y)/(1230-1204),0,1); w=np.where(y<1230,P.get('wmid',2.4)+(P.get('wfork',2.0)-P.get('wmid',2.4))*t3,w)
    b=np.clip((y-1247)/(1268-1247),0,1); b=b*b*(3-2*b)*P.get('band',4.3)
    return (lambda u: np.interp(np.asarray(u)*s[-1],s,w)),(lambda u: np.interp(np.asarray(u)*s[-1],s,b))
wCL,bCL=contour_wb(pathCL); wCR,bCR=contour_wb(pathCR)
# ---- folds: tail -> fold -> T on the contour ----
fl=trace_cols(B,range(668,800,1),1238,half=4); fr=trace_cols(B,range(988,857,-1),1240,half=4)
def ser(t):
    t=t[~np.isnan(t[:,1])]; return t[:,0],t[:,1]
xl,yl0=ser(fl); xr,yr0=ser(fr)
xs=np.arange(668,798,1)+0.5
yl=np.interp(xs,xl,yl0); yr=np.interp(2*c-xs,xr[::-1],yr0[::-1])
ys_=savgol_filter(0.5*(yl+yr),41,3)
iT=at_y(pathCL,P.get('Ty',1232.4)); T=(float(pathCL[iT,0]),float(pathCL[iT,1]))
fold=[(P.get('tailx',657.0),ys_[0]-1.7)]+[(x,y) for x,y in zip(xs[:-8:12],ys_[:-8:12])]+[(797.0,float(np.interp(797,xs,ys_))),T]
pathFL=catmull(fold,14); pathFR=pathFL.copy(); pathFR[:,0]=2*c-pathFR[:,0]
def w_fold(u):
    u=np.asarray(u,float)
    a=np.clip(u/P.get('tailu',0.24),0,1); a=a*a*(3-2*a)
    wf=P.get('wfold',2.7)
    w=0.2+(wf-0.2)*a
    k=np.clip((u-0.93)/0.07,0,1); w=w-(wf-P.get('wTend',2.1))*k
    return w
# ---- arch ----
iE=at_y(pathCL,P.get('Ey',1236.4)); E=(float(pathCL[iE,0]),float(pathCL[iE,1]))
apex=P.get('apex',1228.6)
archpts=[E]+[tuple(p) for p in P.get('arch',[[810.0,1233.5],[813.6,1231.0],[818.2,1229.5],[823.4,1228.8]])]+[(c,apex)]
archpts=archpts+mir(archpts[::-1])[1:]
pathA=catmull(archpts,12)
sA=arclen(pathA)
def w_arch(u):
    u=np.asarray(u,float); m=np.minimum(u,1-u)
    return P.get('warch',2.2)+(P.get('warchE',2.3)-P.get('warch',2.2))*np.clip(1-m/0.15,0,1)
# ---- regions (supersampled pixel-centre polygon tests) ----
def polymask(poly):
    ss=4; m=np.zeros(((Y1-Y0)*ss,(X1-X0)*ss),np.uint8)
    p=(np.array(poly)-[X0,Y0])*ss
    cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],1,lineType=cv2.LINE_8,shift=4)
    sub=m[ss//2::ss,ss//2::ss]; out=np.zeros((H,W),bool); out[Y0:Y1,X0:X1]=sub>0; return out
iEl=iE; iEr=at_y(pathCR,E[1])
gap=[tuple(p) for p in pathCL[iEl:]]+[(float(pathCL[-1,0]),1500),(float(pathCR[-1,0]),1500)]+[tuple(p) for p in pathCR[iEr:][::-1]]+[tuple(p) for p in pathA[::-1]]
tri=[tuple(p) for p in pathCL[:iEl+1]]+[tuple(p) for p in pathA]+[tuple(p) for p in pathCR[:iEr+1][::-1]]
cheekL=[(X0-20,Y0-20),(X0-20,float(pathFL[0,1]))]+[tuple(p) for p in pathFL]+[tuple(p) for p in pathCL[:iT+1][::-1]]+[(c,Y0-20)]
lab=np.zeros((H,W),np.uint8)
lab[polymask(cheekL)]=1; lab[polymask(mir(cheekL))]=2; lab[polymask(tri)]=3; lab[polymask(gap)]=4
# ---- base ----
def oldmask(img):
    l=lum(img).astype(np.float32)
    clo=cv2.morphologyEx(l,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
    m=(clo-l>9)|((img[...,2]>img[...,0]-12)&(l>110))|(np.abs(img-BGc).max(2)<8)
    m&=win
    keep=(yy<1209)&(np.abs(xx-c)<6)
    m=cv2.dilate((m&~keep).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&win&~keep
    m[:Y0+4]=False
    return m
def base(img):
    m=oldmask(img); out=img.copy()
    pad=10; sl=(slice(Y0-pad,Y1+pad),slice(X0-pad,X1+pad))
    u8=np.clip(img[sl]+0.5,0,255).astype(np.uint8)
    for k in (0,1,2,3):
        reg=(lab==k)[sl]; src=reg&~m[sl]; tgt=reg&m[sl]
        if tgt.sum()==0: continue
        f=cv2.inpaint(u8,(~src).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)
        o=out[sl]; o[tgt]=f[tgt]; out[sl]=o
    out[(lab==4)&win]=BGc
    return out,m
baseB,mB=base(B)
band_cols=[(199,219,232),(184,197,211),(176,188,202),(174,185,200)]
out=baseB.copy()
out,_=render(out,pathA,w_arch,fill_neg=out,fill_pos=out,ink=INK)
# contour L travels downward: skin (outer) side is its right-hand (+)? travel down (0,1): right-hand = -x = outer -> band_side=+1
out,_=render(out,pathCL,wCL,band=bCL,band_side=+1,band_cols=band_cols,fill_neg=out,fill_pos=out,ink=INK)
out,_=render(out,pathCR,wCR,band=bCR,band_side=-1,band_cols=band_cols,fill_neg=out,fill_pos=out,ink=INK)
out,_=render(out,pathFL,w_fold,fill_neg=out,fill_pos=out,ink=INK)
out,_=render(out,pathFR,w_fold,fill_neg=out,fill_pos=out,ink=INK)
t=np.clip((yy-P.get('xf0',1350))/(P.get('xf1',1376)-P.get('xf0',1350)),0,1)[...,None]
RB=out*(1-t)+B*t
B2=np.where(win[...,None],RB,B)
# ---- clothed: keep everything above the hem skin-side edge / the crotch bottom ----
tg=json.load(open(D+'/r2/targets.json')); xe=np.array(tg['xe'],float); EL=np.array(tg['EL'],float)
Ecol=np.full(W,-1.0)
for x in range(X0,X1):
    if x<=806: Ecol[x]=np.interp(x+0.5,xe,EL) if x>=622 else -1
    elif x>=851: xm=2*c-(x+0.5); Ecol[x]=np.interp(xm,xe,EL) if xm>=622 else -1
    else:
        col=C[1222:1246,x]; ok=(np.abs(col-BGc).max(1)<10)|isskin(col[None])[0]
        r=np.nonzero(ok)[0]; Ecol[x]=min(1222+r[0] if len(r) else 1237,1237)
dn=(yy+0.5<Ecol[None,:]+1.0)&win
C2=np.where(dn[...,None],C,np.where(win[...,None],RB,C))
tag=P.get('tag','t02')
S(B2,D+'/stages2/B_%s.png'%tag); S(C2,D+'/stages2/C_%s.png'%tag)
S(np.dstack([lab*60]*3).astype(np.float32),D+'/r2/%s_lab.png'%tag)
np.save(D+'/stages2/%s_dn.npy'%tag,dn[Y0:Y1,X0:X1])
print('T',T,'E',E, 'Ecol 806..851',[int(Ecol[x]) for x in range(806,852,5)])
