from common14 import *
import json, sys
C,B=stage_load('s5')
G=np.load(ST+'/shortsC.npy'); pale13=np.load(ST+'/pale13.npy'); BGm=np.load(ST+'/BGm_B.npy')
l=lum(B)
PREVIEW='--preview' in sys.argv
# ---------- geometry ----------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
ink=l<110
outer_ink=ink&dil(BGm,7)
bandm=isband(B)
bandz=dil(bandm,1)&((B[...,2]>B[...,0]-45)|bandm)   # band + its cool transition pixels
# fold lines (traced on v13 bare) -> smooth polylines
foldL=[(668,1238.5),(680,1241),(696,1243.6),(712,1245.5),(728,1247.3),(744,1247.3),(760,1245.5),(776,1242.3),(792,1237.3),(803,1233.5)]
foldR=[(852,1233.0),(866,1234.2),(882,1238.4),(898,1241.8),(914,1243.8),(930,1244.8),(946,1244.9),(962,1243.4),(976,1241.6)]
cleft=[(826.2,1016),(826.8,1030),(827.7,1040),(829.2,1050),(830.8,1060),(832.2,1070),(833.2,1080),(833.6,1090),(833.7,1100),(833.8,1120),(833.1,1140),(832.8,1150),(832.1,1160),(831.5,1170),(830.7,1180),(829.3,1190),(828.0,1199)]
# lower repaint boundary per column (just below the folds, extended outward to the outlines)
xs_b=np.array([560,600,640,668]+[p[0] for p in foldL]+[814,827,840]+[p[0] for p in foldR]+[1010,1050,1100],float)
ys_b=np.array([1226,1229,1234,1238.5]+[p[1] for p in foldL]+[1237,1236,1237]+[p[1] for p in foldR]+[1236,1230,1226],float)
ybot=np.interp(np.arange(W),xs_b,ys_b)+3.0
YTOP=925
R=(~BGm)&(yy>=YTOP)&(yy<=ybot[None,:])&~outer_ink&~bandz
R&=(xx>560)&(xx<1100)
# ---------- pale (untanned) alpha with a crisp smooth edge ----------
# waist tan line: an even ~18 px band above the waistband's top edge, carried to the hip outlines
topx=[];topy=[]
for x in range(668,995,4):
    ys=np.nonzero(pale13[:,x])[0]; topx.append(x); topy.append(ys.min())
topy=list(smooth_pts(np.array(topy,float)[:,None],5)[:,0])
tx=np.array([560,640,650,658]+topx+[1004,1012,1100],float); ty=np.array([943,943,942.5,942.5]+topy+[946,947,947],float)
ytan=np.interp(np.arange(W),tx,ty)
# crescent lower tan line (from v13, smoothed); pale under the shorts' crotch down to the folds
botx=[];boty=[]
for x in range(602,1058,2):
    ys=np.nonzero(pale13[:,x])[0]
    if len(ys): botx.append(x); boty.append(ys.max()+0.5)
boty=np.array(boty); bx_=np.array(botx)
sel=(bx_<790)|(bx_>866)
boty_s=smooth_pts(boty[sel][:,None],9)[:,0]
ybt=np.interp(np.arange(W),list(bx_[sel][bx_[sel]<790])+[795,828,861]+list(bx_[sel][bx_[sel]>866]),
              list(boty_s[bx_[sel]<790])+[1238,1240,1238]+list(boty_s[bx_[sel]>866]))
ybt[:600]=0; ybt[1059:]=0
# signed distance (vertical) -> crisp ~1.5 px edge
d_top=yy-ytan[None,:]; d_bot=ybt[None,:]-yy
Palpha=np.clip(np.minimum(d_top,d_bot)/1.3+0.5,0,1)
# the crescent's outer ends meet the outline: fade sideways with the body
Palpha*=(~BGm)
# ---------- shade map (cel shapes designed from the form; light from image-right, slightly above) ----------
def polymask_aa(pts,ss=4):
    im=Image.new('L',(W*1,H*1),0)
    big=Image.new('L',(W//1,H//1),0)
    # supersample only the bbox
    P=np.array(pts); x0,y0=np.floor(P.min(0)).astype(int)-2; x1,y1=np.ceil(P.max(0)).astype(int)+2
    x0=max(x0,0); y0=max(y0,0); x1=min(x1,W); y1=min(y1,H)
    sm=Image.new('L',((x1-x0)*ss,(y1-y0)*ss),0)
    ImageDraw.Draw(sm).polygon([((x-x0)*ss,(y-y0)*ss) for x,y in P],fill=255)
    sm=sm.resize((x1-x0,y1-y0),Image.BOX)
    M=np.zeros((H,W),np.float32); M[y0:y1,x0:x1]=np.array(sm,np.float32)/255.; return M
bL=catmull([(736,YTOP-2),(722,945),(700,975),(680,1010),(668,1050),(664,1095),(670,1140),(686,1176),(712,1203),(752,1222),(795,1229),(822,1222),(830,1214)],10)
polyL=[tuple(p) for p in bL]+[(830,1270),(555,1270),(555,YTOP-2)]
bR=catmull([(829,1014),(838,1045),(843,1085),(846,1125),(851,1165),(866,1198),(898,1219),(942,1230),(978,1235),(1004,1243),(1020,1256)],10)
polyR=[tuple(p) for p in bR]+[(1020,1272),(829,1272)]
SH=np.maximum(polymask_aa(polyL),polymask_aa(polyR))
shade=cv2.GaussianBlur(SH,(0,0),1.1)
# gentle roundness inside the lit domes (very low contrast)
dome=np.zeros((H,W),np.float32)
for cx,cy,rx,ry in [(742,1080,95,120),(925,1075,100,125)]:
    r=np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2); dome=np.maximum(dome,np.clip(1-r,0,1))
dome=cv2.GaussianBlur(dome,(0,0),6)
# fold occlusion: near the lower cleft and the gluteal folds
fm=np.zeros((H,W),np.uint8)
cv2.polylines(fm,[np.int32(np.round(np.array(foldL)))],False,255,1)
cv2.polylines(fm,[np.int32(np.round(np.array(foldR)))],False,255,1)
cv2.polylines(fm,[np.int32(np.round(np.array([p for p in cleft if p[1]>1100])))],False,255,1)
dist=cv2.distanceTransform((fm==0).astype(np.uint8),cv2.DIST_L2,5)
F=np.exp(-dist/4.0)*0.8
F*= (yy>1080)
# ---------- palette ----------
TL=np.array([228,163,138.]); TS=np.array([183,115,92.]); TF=np.array([160,96,76.])
PL=np.array([243,207,180.]); PS=np.array([216,168,139.]); PF=np.array([198,150,121.])
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
tan=mix(mix(np.broadcast_to(TL,(H,W,3)),np.broadcast_to(TS,(H,W,3)),shade),np.broadcast_to(TF,(H,W,3)),F)
pal=mix(mix(np.broadcast_to(PL,(H,W,3)),np.broadcast_to(PS,(H,W,3)),shade),np.broadcast_to(PF,(H,W,3)),F)
NEW=mix(tan,pal,Palpha)
NEW=NEW*(1+0.035*dome[...,None]*(1-shade[...,None]))
# subtle sacral groove shadow (lower back, above the cleft)
gro=np.exp(-((xx-828)/3.5)**2)*np.clip((yy-925)/20,0,1)*np.clip((1022-yy)/40,0,1)*0.10
# (groove removed in v14: read as a seam)
np.save(ST+'/butt_R.npy',R); np.save(ST+'/butt_Palpha.npy',Palpha)
save(NEW,ST+'/butt_NEW.png')
# composite with a soft seam at the top (YTOP..YTOP+6) and bottom outer extensions
wtop=np.clip((yy-YTOP)/6.0,0,1)
wb=np.clip((ybot[None,:]-yy)/8.0,0,1)
outer=(xx<668)|(xx>976)
wbot=np.where(outer,wb,1.0)
w=R*wtop*wbot
B2=blend(B,NEW,w)
vis=~dil(G,0)
C2=blend(C,NEW,w*vis)
stage_save('s6a',C2,B2)
if PREVIEW:
    save(B2[880:1300,560:1100],D+'/work/butt_prev_B.png'); save(C2[880:1300,560:1100],D+'/work/butt_prev_C.png')
