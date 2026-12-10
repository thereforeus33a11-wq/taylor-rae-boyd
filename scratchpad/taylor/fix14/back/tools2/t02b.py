# t02 (v2): cheek contours (fold+branch, tapered tails), rounded thigh-gap arch, inner-thigh lines with rim bands.
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from strokes import catmull, render, nearest, arclen
from scipy.signal import savgol_filter
from scipy.interpolate import UnivariateSpline
D=sys.path[0]+'/..'
P=json.load(open(sys.argv[1])) if len(sys.argv)>1 else {}
B=L(D+'/stages2/B_t01.png'); C=L(D+'/stages2/C_t01.png')
c=828.5; BGc=np.array([203,202,202.]); INK=(20,11,14)
X0,X1,Y0,Y1=630,1030,1192,1380
yy,xx=np.mgrid[0:H,0:W]
# ---------- fold (cheek lower contour), symmetric ----------
fl=trace_cols(B,range(668,800,1),1238,half=4); fr=trace_cols(B,range(988,857,-1),1240,half=4)
def ser(t):
    t=t[~np.isnan(t[:,1])]; return t[:,0],t[:,1]
xl,yl0=ser(fl); xr,yr0=ser(fr)
xs=np.arange(668,798,1)+0.5
yl=np.interp(xs,xl,yl0); yr=np.interp(2*c-xs,xr[::-1],yr0[::-1])
ys_=savgol_filter(0.5*(yl+yr),41,3)
J=tuple(P.get('J',[805.2,1232.2]))
fold=[(x,y) for x,y in zip(xs[::12],ys_[::12])]
tail=[(P.get('tailx',657.0),ys_[0]-1.6)]
yend=float(np.interp(796,xs,ys_))
branch=P.get('branch',[[809.0,1228.8],[813.6,1223.4],[818.4,1217.4],[822.6,1211.8],[825.8,1207.4],[828.4,1204.0]])
ptsL=tail+fold+[(796.0,yend),J]+[tuple(p) for p in branch]
pathL=catmull(ptsL,14)
pathR=pathL[::-1].copy(); pathR[:,0]=2*c-pathR[:,0]
sL=arclen(pathL); uJ=sL[np.argmin(np.hypot(pathL[:,0]-J[0],pathL[:,1]-J[1]))]/sL[-1]
def w_fold(u):
    u=np.asarray(u,float)
    a=np.clip(u/P.get('tailu',0.22),0,1); a=a*a*(3-2*a)            # tail taper
    wf=P.get('wfold',2.7)
    w=0.25+(wf-0.25)*a
    # thinner around the junction and up the branch
    k=np.clip((u-(uJ-0.06))/0.06,0,1); w=w-(wf-P.get('wJ',2.1))*k
    k2=np.clip((u-uJ)/(1-uJ),0,1); w=w-(P.get('wJ',2.1)-P.get('wfork',1.9))*k2
    return w
# ---------- gap contour ----------
def side_fit(img,xg,flip):
    t=trace_rows(img,range(1300,1400),xg,half=4,thr=150)
    sp=np.polyfit(t[:,1],t[:,0],2); return sp
pl=side_fit(B,805,False); pr=side_fit(B,851,True)
def xLf(y):   # left thigh line centre
    y=np.asarray(y,float)
    xo=np.polyval(pl,y)                     # own bottom trace
    xm=0.5*(np.polyval(pl,y)+2*c-np.polyval(pr,y))
    sym=np.polyval(np.polyfit([1250,1262,1276,1290,1304,1320],[0,0,0,0,0,0],1),y)
    return xo,xm
# symmetric upper part from the mirrored average of the old traces, smoothed
tl=trace_rows(B,range(1244,1400),808,half=4,thr=150); tr=trace_rows(B,range(1244,1400),848,half=4,thr=150)
yv=tl[:,1]; avg=0.5*(tl[:,0]+(2*c-tr[:,0]))
spA=UnivariateSpline(yv,avg,k=3,s=len(yv)*P.get('sm',0.06))
spLo=UnivariateSpline(yv,tl[:,0],k=3,s=len(yv)*0.05); spRo=UnivariateSpline(yv,tr[:,0],k=3,s=len(yv)*0.05)
def blendw(y):  # 0 = symmetric, 1 = own side trace
    t=np.clip((np.asarray(y)-1318)/30.0,0,1); return t*t*(3-2*t)
ysamp=np.arange(1250,1381,3.0)
leftL=[(float((1-blendw(y))*spA(y)+blendw(y)*spLo(y)),float(y)) for y in ysamp[::-1]]
rightR=[(float((1-blendw(y))*(2*c-spA(y))+blendw(y)*spRo(y)),float(y)) for y in ysamp]
apex=P.get('apex',1231.0)
archL=P.get('arch',[[808.1,1245.0],[808.6,1240.8],[809.9,1237.4],[812.2,1234.6],[815.6,1232.6],[820.0,1231.5],[824.4,1231.1]])
archL=[tuple(p) for p in archL]+[(c,apex)]
archR=[(2*c-x,y) for x,y in archL[::-1][1:]]
pathG=catmull(leftL+archL+archR+rightR,10)
sG=arclen(pathG); LG=sG[-1]
ypt=pathG[:,1]
def wy(y):   # thigh-line width by y
    t=np.clip((y-1252)/(1338-1252),0,1); t=t*t*(3-2*t); return P.get('wtop',2.9)+(P.get('wbot',3.9)-P.get('wtop',2.9))*t
wv=np.where(ypt>1250,wy(ypt),0)
# arch: width falls to warch at the apex
inarch=ypt<=1250
da=np.clip((1250-ypt)/(1250-apex),0,1)
wv=np.where(inarch,P.get('wtop',2.9)+(P.get('warch',2.4)-P.get('wtop',2.9))*np.sqrt(da),wv)
bv=np.clip((ypt-1246)/(1266-1246),0,1); bv=bv*bv*(3-2*bv)*P.get('band',4.3)
def w_gap(u): return np.interp(np.asarray(u)*LG,sG,wv)
def b_gap(u): return np.interp(np.asarray(u)*LG,sG,bv)
band_cols=[(199,219,232),(184,197,211),(176,188,202),(174,185,200)]
# clothed: two straight-up thigh lines into the denim
upL=[(808.0,1244.0),(808.1,1238.0),(808.2,1230.0)]
pathCL=catmull(leftL+upL,10); pathCR=catmull([(2*c-x,y) for x,y in upL[::-1]]+rightR,10)
def mkw(path):
    s=arclen(path); y=path[:,1]; w=np.where(y>1250,wy(y),P.get('wtop',2.9)); b=np.clip((y-1246)/20,0,1); b=b*b*(3-2*b)*P.get('band',4.3)
    return (lambda u: np.interp(np.asarray(u)*s[-1],s,w)),(lambda u: np.interp(np.asarray(u)*s[-1],s,b))
wCL,bCL=mkw(pathCL); wCR,bCR=mkw(pathCR)
# ---------- base (lines removed) ----------
def sdf(path):
    sd,_,_=nearest(xx[Y0:Y1,X0:X1]+0.5,yy[Y0:Y1,X0:X1]+0.5,path); o=np.full((H,W),1e3); o[Y0:Y1,X0:X1]=sd; return o
SDG=sdf(pathG); SDCL=sdf(pathCL); SDCR=sdf(pathCR)
win=np.zeros((H,W),bool); win[Y0:Y1,X0:X1]=True
def base_from(img):
    l=lum(img).astype(np.float32)
    clo=cv2.morphologyEx(l,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
    ink=(clo-l>10)
    blue=(img[...,2]>img[...,0]-12)&(l>110)
    bg=np.abs(img-BGc).max(2)<8
    m=(ink|blue|bg)&win
    m[:1207,:]=False; m[1207:1212,:]&= ~((xx[1207:1212]>820)&(xx[1207:1212]<837))   # keep the cleft line ending at the fork
    m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&win
    m[:1205,:]=False
    u8=np.clip(img+0.5,0,255).astype(np.uint8)
    sub=u8[Y0-8:Y1+8,X0-8:X1+8]; mm=m[Y0-8:Y1+8,X0-8:X1+8].astype(np.uint8)
    f=cv2.inpaint(sub,mm,6,cv2.INPAINT_TELEA).astype(np.float32)
    out=img.copy(); out[Y0-8:Y1+8,X0-8:X1+8]=np.where(mm[...,None]>0,f,img[Y0-8:Y1+8,X0-8:X1+8])
    return out,m
baseB,mB=base_from(B)
def gapfill(base,SDs):
    out=base.copy()
    g=np.zeros((H,W),bool)
    for SD,sg in SDs: g|=(SD*sg>0)&(np.abs(SD)<60)
    # interior of the gap: flood from a seed below the arch
    return out,g
# gap interior masks via polygon fill (supersampled coverage handled by the stroke AA; interior = background)
def poly_mask(path,close_bottom=1400):
    pts=np.vstack([path,[[path[-1,0],close_bottom],[path[0,0],close_bottom]]])
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(pts*4).astype(np.int32)],1,lineType=cv2.LINE_8,shift=2); return m.astype(bool)
gB=poly_mask(pathG)
gC=poly_mask(np.vstack([pathCL,pathCR]))
def compose(base,gmask,paths_gap,clothed=False):
    out=base.copy(); out=np.where((gmask&win)[...,None],BGc,out)
    for pth,wf,bf in paths_gap:
        out,_=render(out,pth,wf,band=bf,band_side=-1,band_cols=band_cols,fill_neg=out,fill_pos=out,ink=INK)
    for pth,wf in ((pathL,w_fold),(pathR,lambda u: w_fold(1-np.asarray(u)))):
        out,_=render(out,pth,wf,fill_neg=out,fill_pos=out,ink=INK)
    return out
RB=compose(baseB,gB,[(pathG,w_gap,b_gap)])
RC=compose(baseB,gC,[(pathCL,wCL,bCL),(pathCR,wCR,bCR)],True)
# bottom crossfade into the untouched lines
def xfade(R,old):
    t=np.clip((yy-P.get('xf0',1346))/(P.get('xf1',1370)-P.get('xf0',1346)),0,1)[...,None]
    o=R*(1-t)+old*t
    o[Y1:]=old[Y1:]; return o
RB=xfade(RB,B); RC=xfade(RC,C)
# clothed: keep denim + its outline
d=np.abs(C-B).max(2)
dn=(d>12)&(yy<=1235)&win
dn=cv2.dilate(dn.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(yy<=1236)&(d>3)
C2=np.where(win[...,None]&~dn[...,None],RC,C)
B2=np.where(win[...,None],RB,B)
tag=P.get('tag','t02')
S(B2,D+'/stages2/B_%s.png'%tag); S(C2,D+'/stages2/C_%s.png'%tag)
np.save(D+'/stages2/%s_dn.npy'%tag,dn[Y0:Y1,X0:X1])
print('uJ',uJ,'J',J)
