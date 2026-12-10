from common14 import *
import sys
C,B=stage_load('s6a')
BGm=np.load(ST+'/BGm_B.npy'); SH=np.load(ST+'/shortsC.npy')
NEW=load(ST+'/butt_NEW.png')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
LINE=(40,19,16)
# ---------- geometry ----------
foldL=[(662,1236.5),(680,1241),(696,1243.6),(712,1245.5),(728,1247.3),(744,1247.3),(760,1245.5),(776,1242.3),(788,1238.6),(797,1235.6),(804,1232.6),(810,1228.6),(815.5,1222.8),(820.5,1215.5),(824.3,1208.5),(827.0,1202.5)]
foldR=[(828.6,1202.5),(831.4,1208.5),(835.2,1215.5),(840.2,1222.8),(845.7,1228.6),(851.5,1232.2),(858,1233.6),(866,1234.6),(882,1238.4),(898,1241.8),(914,1243.8),(930,1244.8),(946,1244.9),(962,1243.4),(980,1241.0)]
wL=[0.3,1.2,1.8,2.2,2.6,2.8,2.8,2.8,2.8,2.7,2.5,2.2,2.0,1.8,1.5,1.2]
wR=wL[::-1][:6]+[2.6,2.7,2.8,2.8,2.8,2.6,2.4,1.9,1.3,0.3][:9]
assert len(wR)==len(foldR), (len(wR),len(foldR))
cleft=[(826.2,1016),(826.8,1030),(827.7,1040),(829.2,1050),(830.8,1060),(832.2,1070),(833.2,1080),(833.6,1090),(833.7,1100),(833.8,1120),(833.1,1140),(832.1,1160),(830.7,1180),(829.0,1194),(827.8,1202.5)]
wc=[0.3,1.0,1.6,2.0,2.3,2.4,2.5,2.5,2.5,2.5,2.5,2.4,2.2,1.8,1.3]
U=[(807.4,1304),(808.2,1292),(809.0,1282),(808.7,1270),(807.9,1258),(807.2,1248),(807.4,1241.5),(808.4,1238.2),(810.0,1236.6),(814.5,1234.4),(821,1233.4),(827.8,1233.1),(834.6,1233.4),(841,1234.4),(845.5,1236.6),(847.6,1239.6),(848.4,1245),(848.0,1256),(847.4,1268),(847.5,1282),(847.9,1292),(848.2,1304)]
wU=[3.0]*7+[2.9,2.7,2.5,2.4,2.4,2.4,2.5,2.7]+[3.0]*7
dimL=[(779,961),(780.5,968),(784,975),(791,983)]
dimR=[(882,961),(880.5,968),(877,975),(870,983)]
# curve helpers
def curve_y(pts,x):
    p=np.array(catmull(pts,12)); o=np.argsort(p[:,0]); return np.interp(x,p[o,0],p[o,1])
Ucat=np.array(catmull(U,14))
# gap interior (bare): below the arch, between legs
gap=np.zeros((H,W),bool)
for y in range(1228,1306):
    left=Ucat[(Ucat[:,1]>=y-0.5)&(Ucat[:,1]<y+0.5)&(Ucat[:,0]<827.8)]
    right=Ucat[(Ucat[:,1]>=y-0.5)&(Ucat[:,1]<y+0.5)&(Ucat[:,0]>827.8)]
    if len(left) and len(right):
        gap[y,int(np.ceil(left[:,0].max())):int(np.floor(right[:,0].min()))+1]=True
# closure region: above arch, below the cheek curves
pL=np.array(catmull(foldL,12)); pR=np.array(catmull(foldR,12))
clos_poly=[tuple(p) for p in pL if p[0]>=800]+[tuple(p) for p in pR if p[0]<=856]+[(856,1240),(800,1240)]
closure=poly(clos_poly)&~gap&box(798,1196,858,1246)
# ---------- 1. thigh-top cleanup + bands (computed on B) ----------
fy=np.interp(xx[0],np.r_[[p[0] for p in pL if p[0]<806]],np.r_[[p[1] for p in pL if p[0]<806]])
fyR=np.interp(xx[0],np.r_[[p[0] for p in pR if p[0]>850]],np.r_[[p[1] for p in pR if p[0]>850]])
fold_y=np.where(xx[0]<828,fy,fyR)
below=(yy>fold_y[None,:]+2.5)
win=box(772,1228,886,1294)&below
Rr=B[...,0]+1e-3; pale_like=(B[...,1]/Rr>0.66)&(lum(B)>110)
bandish=isband(B)|((lum(B)>85)&(B[...,2]>B[...,0]-40))
inkm=lum(B)<70
legs=np.zeros((H,W),bool)
for y in range(1236,1280):
    for x0,x1 in [(799,812),(843,858)]:
        r=inkm[y,x0:x1]
        if r.any(): pass
fixm=win&(pale_like|bandish)&~BGm&~inkm
fixm=dil(fixm,1)&win&~BGm&~inkm
fixm&=~(box(806,1228,850,1296))   # keep the gap/outline columns out
B1=neighbor_fill(B,fixm,r=2,excl=inkm|BGm|bandish|pale_like)
# legs: everything around the old leg outlines (1232-1302) is rebuilt: tan skin outside, bg inside
legzone=(box(796,1232,814,1302)|box(841,1232,860,1302))
inside_gap=gap|(box(808,1228,848,1302)&(xx>808.5)&(xx<847))
B1[legzone&inside_gap]=BG
tanlike=(B1[...,1]/(B1[...,0]+1e-3)<0.64)&(lum(B1)>95)&(lum(B1)<150)
src=box(770,1236,890,1312)&below&tanlike&~legzone&~BGm&~inkm
tanf,_tw=smooth_field(B1,src,5)
lz=legzone&~inside_gap&below
B1[lz]=tanf[lz]
# bands: tapered at the top, painted along the outer side of each leg (profile sampled from the v13 band below)
prof=np.array([[199,219,232],[182,196,210],[174,186,201],[174,185,200],[176,184,198]],np.float32)
def smoothstep(t): t=np.clip(t,0,1); return t*t*(3-2*t)
for side,wfull in [('L',4.6),('R',5.6)]:
    for y in range(1238,1302):
        pts=Ucat[(Ucat[:,1]>=y-0.5)&(Ucat[:,1]<y+0.5)]
        pts=pts[pts[:,0]<827.8] if side=='L' else pts[pts[:,0]>827.8]
        if not len(pts): continue
        xc=pts[:,0].mean(); half=1.5
        e=xc-half if side=='L' else xc+half
        w=wfull*smoothstep((y-1239)/27.0)
        if w<=0.05: continue
        for x in range(int(e)-9,int(e)+10):
            d=(e-(x+0.5)) if side=='L' else ((x+0.5)-e)
            if d<-0.5: continue
            cov=np.clip(w-d+0.5,0,1)*np.clip(d+1.0,0,1)
            if cov<=0: continue
            col=prof[min(int(max(d,0)/max(w,1e-3)*len(prof)),len(prof)-1)]
            B1[y,x]=B1[y,x]*(1-cov)+col*cov
# ---------- 2. bare closure ----------
reset=box(796,1192,860,1242)&~below&~gap
B1[reset]=NEW[reset]
B1[gap]=BG
cl_col=np.array([212,163,134],np.float32)
# soft occlusion toward the cleft end / cheek curves
d_top=np.clip((yy-1202)/30,0,1)
shade=cl_col[None,None,:]*(0.90+0.10*d_top[...,None])
B1[closure]=shade[closure]
# corner strips between the fold and the arch corners: tan (thigh side of the fold)
below1=(yy>fold_y[None,:]+0.8)
cz=(box(792,1228,812,1246)|box(843,1228,866,1246))&below1&~gap&~inside_gap
B1[cz]=tanf[cz]
# old doubled fold residue just under the new folds -> local tan
uz=(yy>fold_y[None,:]+1.6)&(yy<fold_y[None,:]+9)&(xx>650)&(xx<1000)&~BGm&~isband(B1)&~dil(BGm,3)&~legzone
refm=(yy>fold_y[None,:]+9)&(yy<fold_y[None,:]+18)&(xx>640)&(xx<1010)&~BGm&~dil(BGm,4)&(lum(B1)>95)
ref,_rw=smooth_field(B1,refm,4)
dark=uz&(lum(B1)<lum(ref)-8)
dark=dil(dark,1)&uz
B1[dark]=ref[dark]
# ---------- 3. lines ----------
for pts,wd,col in [(cleft,wc,LINE),(foldL,wL,LINE),(foldR,wR,LINE),
                   (dimL,[0.3,1.3,1.3,0.3],(120,72,56)),(dimR,[0.3,1.3,1.3,0.3],(120,72,56))]:
    paint(B1,stroke_cov(pts,wd),col)
paint(B1,stroke_cov(U,wU,n=14),INK)
# ---------- 4. clothed: take B's result wherever the shorts don't cover ----------
# blend back into the untouched v13 legs below 1300
wj=np.clip((1308-yy)/8.0,0,1)[...,None]
jz=box(796,1298,860,1310)
B1[jz]=(B1*wj+B*(1-wj))[jz]
chg=np.abs(B1-B).max(2)>0
den=SH&(C[...,2]>=C[...,0]-8)&(lum(C)>45)
SH2=SH.copy()
for bx in [box(784,1224,816,1244),box(838,1224,878,1244)]:
    SH2&=~(bx&~dil(den,2))
C1=C.copy(); take=chg&~SH2
take&=~box(811,1228,845,1246)    # between the legs C keeps its own gusset hem + bg
C1[take]=B1[take]
fixc=(box(784,1224,816,1244)|box(838,1224,878,1244))&SH&~SH2
C1[fixc]=B1[fixc]
# clothed legs run straight up into the gusset corners (no arch corner ticks)
for bx,legpts in [(box(800,1226,818,1250),[(807.4,1256),(807.2,1247),(807.6,1240),(808.8,1233)]),
                  (box(838,1226,856,1250),[(848.4,1256),(848.5,1247),(848.0,1240),(846.8,1233)])]:
    lc=np.array(catmull(legpts,12))
    m=bx&~SH2
    for y in range(1226,1250):
        r=lc[(lc[:,1]>=y-0.5)&(lc[:,1]<y+0.5)]
        if not len(r): continue
        xc=r[:,0].mean()
        inner=(xx[y]>xc+1.5) if legpts[0][0]<828 else (xx[y]<xc-1.5)
        row=m[y]&inner
        C1[y,row]=BG
    cov=stroke_cov(legpts,[3.0,3.0,2.9,2.8])*(~SH2)
    paint(C1,cov,INK)
stage_save('s6b',C1,B1)
np.save(ST+'/closure_gap.npy',gap)
if '--preview' in sys.argv:
    import cv2
    for nm,im in [('B',B1),('C',C1)]:
        save(im[880:1300,560:1100],D+f'/work/butt_prev_{nm}.png')
        save(cv2.resize(im[1180:1285,770:890],None,fx=5,fy=5,interpolation=cv2.INTER_NEAREST),D+f'/work/z_crotch{nm}.png')
# ---- clothed gusset corners: one clean rounded join of leg outline and hem ----
corners=[([(816.5,1235.4),(813,1235.9),(810.8,1237.2),(809.6,1239.2),(809.2,1241.5),(809.1,1244.5)],
          [(817.5,1234.2),(812.6,1234.5),(809.6,1236.0),(808.2,1238.6),(807.8,1241.5),(807.6,1245)],[(809.1,1246),(820,1246),(820,1235.4)]),
         ([(839.5,1235.4),(843,1236.0),(845.2,1237.6),(846.4,1239.8),(846.8,1242),(846.9,1244.5)],
          [(838.5,1234.2),(843.4,1234.6),(846.4,1236.4),(847.8,1239.2),(848.2,1242),(848.3,1245)],[(846.9,1246),(836,1246),(836,1235.4)])]
for edge,cen,close in corners:
    gp=poly([tuple(p) for p in edge]+close)&(yy>=1235.6)
    C1[gp]=BG
    paint(C1,stroke_cov(cen,[2.4,2.8,3.0,3.0,3.0,3.0]),INK)
tick=((box(799,1236,806,1248)&(xx<805.9))|(box(850,1236,858,1248)&(xx>849.9)))&(yy>fold_y[None,:]+1.6)
C1[tick]=B1[tick]
stage_save('s6b',C1,B1)
