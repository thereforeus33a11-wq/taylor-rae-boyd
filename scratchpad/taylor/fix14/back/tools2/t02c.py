# t02 (v3): region-aware rebuild of the crotch lines.
#  cheek contours (fold+branch, tapered tails) / gap contour (thigh lines + low arch, corners at the fold-branch junction J)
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
# ---------- cheek contour (left), symmetric ----------
fl=trace_cols(B,range(668,800,1),1238,half=4); fr=trace_cols(B,range(988,857,-1),1240,half=4)
def ser(t):
    t=t[~np.isnan(t[:,1])]; return t[:,0],t[:,1]
xl,yl0=ser(fl); xr,yr0=ser(fr)
xs=np.arange(668,798,1)+0.5
yl=np.interp(xs,xl,yl0); yr=np.interp(2*c-xs,xr[::-1],yr0[::-1])
ys_=savgol_filter(0.5*(yl+yr),41,3)
tb=trace_rows(B,range(1207,1228),826.5,half=3,thr=120); tbr=trace_rows(B,range(1207,1228),830.5,half=3,thr=120)
bx=0.5*(tb[:,0]+2*c-tbr[:,0]); by=tb[:,1]
bxs=savgol_filter(bx,9,2)
J=tuple(P.get('J',[807.0,1232.6]))
fold=[(x,y) for x,y in zip(xs[:-6:12],ys_[:-6:12])]
tail=[(P.get('tailx',657.0),ys_[0]-1.7)]
branch=[(float(x),float(y)) for x,y in zip(bxs[::-3],by[::-3])][::-1]   # bottom (y~1227.5) .. top
branch=[p for p in branch if p[1]<=1226.5]
low=[tuple(p) for p in P.get('blow',[[809.2,1230.2],[811.6,1227.6]])]
fork=(c,1203.6)
ptsL=tail+fold+[(797.0,float(np.interp(797,xs,ys_))),J]+low+sorted(branch,key=lambda p:-p[1])+[fork]
pathL=catmull(ptsL,14)
pathR=pathL[::-1].copy(); pathR[:,0]=2*c-pathR[:,0]
sL=arclen(pathL); uJ=sL[np.argmin(np.hypot(pathL[:,0]-J[0],pathL[:,1]-J[1]))]/sL[-1]
def w_fold(u):
    u=np.asarray(u,float)
    a=np.clip(u/P.get('tailu',0.24),0,1); a=a*a*(3-2*a)
    wf=P.get('wfold',2.7); wJ=P.get('wJ',2.2); wk=P.get('wfork',1.9)
    w=0.2+(wf-0.2)*a
    k=np.clip((u-(uJ-0.07))/0.07,0,1); w=w-(wf-wJ)*k
    k2=np.clip((u-uJ)/(1-uJ),0,1); w=w-(wJ-wk)*k2
    return w
# ---------- gap contour ----------
tl=trace_rows(B,range(1246,1400),808,half=4,thr=150); tr=trace_rows(B,range(1246,1400),848,half=4,thr=150)
yv=tl[:,1]; avg=0.5*(tl[:,0]+(2*c-tr[:,0]))
spA=UnivariateSpline(yv,avg,k=3,s=len(yv)*P.get('sm',0.08))
spLo=UnivariateSpline(yv,tl[:,0],k=3,s=len(yv)*0.05); spRo=UnivariateSpline(yv,tr[:,0],k=3,s=len(yv)*0.05)
def blendw(y):
    t=np.clip((np.asarray(y)-1318)/30.0,0,1); return t*t*(3-2*t)
ysamp=np.arange(1252,1384,3.0)
leftL=[(float((1-blendw(y))*spA(y)+blendw(y)*spLo(y)),float(y)) for y in ysamp[::-1]]
rightR=[(float((1-blendw(y))*(2*c-spA(y))+blendw(y)*spRo(y)),float(y)) for y in ysamp]
upper=[tuple(p) for p in P.get('upper',[[807.3,1246.0],[806.9,1240.0],[806.8,1235.5]])]
arch=[tuple(p) for p in P.get('arch',[[809.4,1231.6],[813.0,1230.8],[818.5,1229.9],[823.5,1229.5]])]
apex=P.get('apex',1229.35)
archL=[J]+arch+[(c,apex)]
gapL=leftL+upper+archL
pathG=catmull(gapL+mir(gapL[::-1])[1:],10)
sG=arclen(pathG); LG=sG[-1]; ypt=pathG[:,1]; xpt=pathG[:,0]
def wy(y):
    t=np.clip((y-1252)/(1338-1252),0,1); t=t*t*(3-2*t); return P.get('wtop',2.9)+(P.get('wbot',3.9)-P.get('wtop',2.9))*t
istop=(ypt<J[1]+0.5)&(np.abs(xpt-c)<c-J[0]+0.5)
wv=np.where(ypt>1250,wy(ypt),P.get('wtop',2.9))
# from y=1250 up to J: wtop -> wJg ; along the arch: wJg -> warch
t1=np.clip((1250-ypt)/(1250-J[1]),0,1); wv=np.where(ypt<=1250,P.get('wtop',2.9)+(P.get('wJg',2.4)-P.get('wtop',2.9))*t1,wv)
ta=np.clip((np.abs(xpt-c)-(c-J[0]))/-(c-J[0]),0,1)
wv=np.where(istop,P.get('wJg',2.4)+(P.get('warch',2.2)-P.get('wJg',2.4))*np.sqrt(ta),wv)
bv=np.clip((ypt-1247)/(1268-1247),0,1); bv=bv*bv*(3-2*bv)*P.get('band',4.3)
def w_gap(u): return np.interp(np.asarray(u)*LG,sG,wv)
def b_gap(u): return np.interp(np.asarray(u)*LG,sG,bv)
band_cols=[(199,219,232),(184,197,211),(176,188,202),(174,185,200)]
# clothed: thigh lines straight up into the denim
upC=[(807.3,1246.0),(807.0,1240.0),(806.9,1234.0),(807.0,1226.0)]
pathCL=catmull(leftL+upC,10); pathCR=catmull(mir(upC[::-1])+rightR,10)
def mkw(path):
    s=arclen(path); y=path[:,1]; w=np.where(y>1250,wy(y),P.get('wtop',2.9)); b=np.clip((y-1247)/21,0,1); b=b*b*(3-2*b)*P.get('band',4.3)
    return (lambda u: np.interp(np.asarray(u)*s[-1],s,w)),(lambda u: np.interp(np.asarray(u)*s[-1],s,b))
wCL,bCL=mkw(pathCL); wCR,bCR=mkw(pathCR)
# ---------- region labels ----------
def fill(poly,val,lab):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(poly)*8).astype(np.int32)],1,lineType=cv2.LINE_8,shift=3)
    lab[m>0]=val
def labels(gappoly):
    lab=np.zeros((H,W),np.uint8)   # 0 thigh
    Jl=J; Jr=(2*c-J[0],J[1])
    iJ=int(np.argmin(np.hypot(pathL[:,0]-J[0],pathL[:,1]-J[1])))
    cheekL=[(X0-20,Y0-20),(X0-20,float(pathL[0,1]))]+[tuple(p) for p in pathL]+[(c,Y0-20)]
    fill(cheekL,1,lab)
    fill([(2*c-x,y) for x,y in cheekL],2,lab)
    tri=[tuple(p) for p in pathL[iJ:]]+[tuple(p) for p in pathR[:len(pathR)-iJ]]   # fork side: J..fork..J'
    tri=tri+[tuple(p) for p in pathG[np.argmin(np.hypot(pathG[:,0]-Jr[0],pathG[:,1]-Jr[1])):np.argmin(np.hypot(pathG[:,0]-Jl[0],pathG[:,1]-Jl[1])):-1]] if False else tri
    fill(tri,3,lab)
    fill(gappoly,4,lab)
    return lab
gpolyB=[tuple(p) for p in pathG]+[(float(pathG[-1,0]),1500),(float(pathG[0,0]),1500)]
gC=np.vstack([pathCL,pathCR]); gpolyC=[tuple(p) for p in gC]+[(float(gC[-1,0]),1500),(float(gC[0,0]),1500)]
labB=labels(gpolyB); labC=labels(gpolyC)
# ---------- base: old lines removed, region-aware ----------
def oldmask(img):
    l=lum(img).astype(np.float32)
    clo=cv2.morphologyEx(l,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
    m=(clo-l>9)|((img[...,2]>img[...,0]-12)&(l>110))|(np.abs(img-BGc).max(2)<8)
    m&=win
    keep=(yy<1209)&(np.abs(xx-c)<6)       # cleft line above the fork stays
    m&=~keep
    m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&win&~keep
    m[:Y0+4]=False
    return m
def base(img,lab):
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
baseB,mB=base(B,labB)
def compose(base,gap_paths):
    out=base.copy()
    for pth,wf,bf in gap_paths:
        out,_=render(out,pth,wf,band=bf,band_side=-1,band_cols=band_cols,fill_neg=out,fill_pos=out,ink=INK)
    out,_=render(out,pathL,w_fold,fill_neg=out,fill_pos=out,ink=INK)
    out,_=render(out,pathR,lambda u: w_fold(1-np.asarray(u)),fill_neg=out,fill_pos=out,ink=INK)
    return out
RB=compose(baseB,[(pathG,w_gap,b_gap)])
# clothed base: same skin as the bare base, the clothed gap (no arch)
baseC=baseB.copy()
baseC[(labC==4)&win]=BGc
fixC=(labC!=4)&(labB==4)&win          # bare gap pixels that are body in the clothed: fill from the bare thigh/cheek fill
if fixC.any():
    b2,_=base(B,labC); baseC[fixC]=b2[fixC]
RC=compose(baseC,[(pathCL,wCL,bCL),(pathCR,wCR,bCR)])
def xfade(R,old):
    t=np.clip((yy-P.get('xf0',1350))/(P.get('xf1',1376)-P.get('xf0',1350)),0,1)[...,None]
    return R*(1-t)+old*t
RB=xfade(RB,B); RC=xfade(RC,C)
d=np.abs(C-B).max(2)
dn=(d>12)&(yy<=1235)&win
dn=cv2.dilate(dn.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(yy<=1236)&(d>3)
C2=np.where(win[...,None]&~dn[...,None],RC,C)
B2=np.where(win[...,None],RB,B)
tag=P.get('tag','t02')
S(B2,D+'/stages2/B_%s.png'%tag); S(C2,D+'/stages2/C_%s.png'%tag)
S(np.dstack([labB*50]*3).astype(np.float32),D+'/r2/%s_lab.png'%tag)
print('uJ %.3f'%uJ)
