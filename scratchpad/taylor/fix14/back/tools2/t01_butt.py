# t01: lower back + buttocks repaint (bare) with one continuous form shading; symmetric hem / tan lines;
#      clothed: hem warped to the symmetric curve, skin-side edge of the leg openings re-anti-aliased,
#      visible skin copied from the new bare render (identical skin in both images).
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from aa import *
from shade import fields, smoothstep
from scipy import ndimage as ndi
D=sys.path[0]+'/..'
PRE='--preview' in sys.argv
C0=L(D+'/work/clothed_clean.png'); B0=L(D+'/work/bare_clean.png')
T=json.load(open(D+'/r2/targets.json')); c=T['c']
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
l0=lum(B0)
bg=(np.abs(B0-np.array([203,202,202])).max(2)<10)
band=(B0[...,2]>B0[...,0]-8)&(l0>135)&~bg
ink=l0<80
def dil(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); return cv2.dilate(m.astype(np.uint8),k)>0
# ---------------- zone (flood fill) ----------------
foldL=[(659,1237.5),(668,1238.0),(680,1239.4),(692,1240.7),(704,1241.7),(716,1242.7),(728,1243.8),(746,1243.8),(764,1244.1),(776,1244.7),(788,1243.0),(800,1240.9),(806,1236)]
foldR=[(850,1234),(857,1240.4),(869,1241.1),(881,1242.9),(899,1243.4),(917,1243.1),(935,1243.8),(953,1242.2),(965,1241.4),(977,1240.6),(984,1240.2)]
wall=np.zeros((H,W),np.uint8)
cv2.polylines(wall,[np.int32(np.round(np.array(foldL)))],False,1,3)
cv2.polylines(wall,[np.int32(np.round(np.array(foldR)))],False,1,3)
cv2.line(wall,(540,1251),(660,1251),1,2); cv2.line(wall,(983,1251),(1120,1251),1,2)
cv2.line(wall,(659,1237),(659,1252),1,2); cv2.line(wall,(984,1240),(984,1252),1,2)
free=(~ink)&(~bg)&(~band)&(wall==0)
free[:788]=False; free[1256:]=False
n,lab=cv2.connectedComponents(free.astype(np.uint8),connectivity=4)
Z=lab==lab[960,830]
# ---------------- pale alpha ----------------
xe=np.array(T['xe'],float); xt=np.array(T['xt'],float); xw=np.array(T['xw'],float)
Wt_l=interp_fn(xw,T['Wt'])
def Wtf(x):
    x=np.asarray(x,float); xm=np.where(x>c,2*c-x,x); return Wt_l(xm)
TL_f=interp_fn(xt,T['T'])
def Tf(x):
    x=np.asarray(x,float); xm=np.where(x>c,2*c-x,x)
    v=TL_f(xm)
    # under the shorts' crotch (between the inner ends of the two tan lines) the skin stays pale down to the gap
    return np.where(xm>806.5,1300.0,v)
X0,X1,Y0,Y1=540,1120,780,1300
covTop=cov_below_curve(Wtf,X0,X1,Y0,Y1)            # y > Wt  (pale side of the waist line)
covBot=1-cov_below_curve(Tf,X0,X1,Y0,Y1)           # y < T   (pale side of the crescent tan line)
Pal=np.zeros((H,W),np.float32); Pal[Y0:Y1,X0:X1]=covTop*covBot
# ---------------- shading ----------------
Pp=json.loads(open(D+'/r2/shadeP.json').read()) if __import__('os').path.exists(D+'/r2/shadeP.json') else dict(light=(0.35,-0.45,0.82),G=22,gw=14,A=55,depth=0.8,hw_pad=45)
F=fields(Pp); I=F['I']
v=smoothstep(0.35,0.90,I)          # 1 lit .. 0 shade
# her-left (shade side) outer hip below the cheek: keep it in shade (no lighter rebound just outside the cheek's rim)
cxL=c-Pp.get('dx',92); cyB=Pp.get('cy',1118)
qL=np.sqrt(((xx-cxL)/Pp.get('rx',118))**2+((yy-cyB)/np.where(yy<cyB,Pp.get('ryt',170),Pp.get('ryb',118)))**2)
capL=1-smoothstep(0.80,1.0,qL)*smoothstep(1110,1160,yy)*(1-smoothstep(735,790,xx))
v=np.minimum(v,np.maximum(capL,v*0.0))
# hair cast shadow on the lower back: the hair (and its outline) above the zone, shifted down-left
hcol=(gr(B0)>0.78)&(l0>105)&~band&~bg&(yy<915)&(yy>700)&(xx>650)&(xx<1010)&~isskin(B0)|((gr(B0)>0.78)&(l0>105)&(B0[...,1]-B0[...,2]>30)&(yy<915)&(yy>700)&(xx>650)&(xx<1010))
hcol&=~Z
hair=hcol|(dil(hcol,3)&(l0<110))
M=np.float32([[1,0,-5],[0,1,8]])
cast=cv2.warpAffine(hair.astype(np.float32),M,(W,H))
cast=np.clip(cv2.GaussianBlur(cast,(0,0),9.0)*1.7-0.15,0,1)
cast=smoothstep(0,1,cast)
cast*=(1-Pal)                      # only on the tan lower back (it never reaches the waist line)
v=v*(1-cast)
# soft occlusion in the cleft and along the gluteal folds (narrow, follows the ink lines)
occ=np.zeros((H,W),np.uint8)
cleft=[(827.0,1030),(829.4,1050),(832.2,1070),(833.6,1090),(833.8,1120),(833.1,1140),(832.1,1160),(830.6,1180),(829.0,1195),(828.0,1206)]
cv2.polylines(occ,[np.int32(np.round(np.array(cleft)))],False,1,1)
dcl=cv2.distanceTransform((occ==0).astype(np.uint8),cv2.DIST_L2,5)
occ2=np.zeros((H,W),np.uint8)
cv2.polylines(occ2,[np.int32(np.round(np.array(foldL)))],False,1,1); cv2.polylines(occ2,[np.int32(np.round(np.array(foldR)))],False,1,1)
dfo=cv2.distanceTransform((occ2==0).astype(np.uint8),cv2.DIST_L2,5)
ao=0.55*np.exp(-dcl/5.0)*smoothstep(1040,1110,yy)+0.6*np.exp(-dfo/6.0)*(yy<1250)
ao=np.clip(ao,0,0.75)
# palette
TLc=np.array([228,163,138.]); TSc=np.array([181,113,90.]); TDc=np.array([160,96,76.])
PLc=np.array([246,209,182.]); PSc=np.array([216,168,139.]); PDc=np.array([198,150,121.])
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
tanC=mix(mix(mix(np.broadcast_to(TSc,(H,W,3)),np.broadcast_to(np.array([173,106,83.]),(H,W,3)),cast),np.broadcast_to(TLc,(H,W,3)),v),np.broadcast_to(TDc,(H,W,3)),ao)
palC=mix(mix(np.broadcast_to(PSc,(H,W,3)),np.broadcast_to(PLc,(H,W,3)),v),np.broadcast_to(PDc,(H,W,3)),ao)
NEW=mix(tanC,palC,Pal)
np.save(D+'/stages2/t01_Pal.npy',Pal[Y0:Y1,X0:X1]); np.save(D+'/stages2/t01_Z.npy',Z)
# ---------------- composite into the bare image (unmix edge pixels) ----------------
def unmix_composite(img_old, skin_old_mask, newskin, region):
    """pixels of `region`: pure skin -> newskin; mixed edge pixels -> keep their non-skin part, swap the skin part."""
    out=img_old.copy()
    pure=skin_old_mask&region
    # old skin estimate everywhere near the region (normalized convolution from pure skin)
    m=pure.astype(np.float32)
    est=np.zeros_like(img_old)
    for s in (1.5,3,6):
        num=cv2.GaussianBlur(img_old*m[...,None],(0,0),s); den=cv2.GaussianBlur(m,(0,0),s)
        e=num/np.maximum(den[...,None],1e-6); ok=(den>0.05)&(est.sum(2)==0)
        est[ok]=e[ok]
    # foreground colour: nearest pure non-skin pixel
    nonskin=~dil(skin_old_mask,1)
    _,idx=ndi.distance_transform_edt(~nonskin,return_indices=True)
    Fg=img_old[idx[0],idx[1]]
    mixed=region&~pure&dil(region,2)
    d=Fg-est; num=((img_old-est)*d).sum(2); den=(d*d).sum(2)
    a=np.clip(num/np.maximum(den,1.0),0,1)
    out[pure]=newskin[pure]
    mm=mixed
    out[mm]=(a[mm][:,None]*Fg[mm]+(1-a[mm][:,None])*newskin[mm])
    return out,a
def dil(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); return cv2.dilate(m.astype(np.uint8),k)>0
bh=cv2.morphologyEx(l0,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))-l0
thinbox=np.zeros((H,W),bool); thinbox[950:995,770:800]=True; thinbox[950:995,860:892]=True
thin=((bh>16)&Z&thinbox)|((bh>30)&Z&(yy>1008)&(yy<1060)&(xx>818)&(xx<838)&(l0<200))
skinB=isskin(B0)&Z&~dil(ink|band|bg,1)&~thin
reg=dil(Z,2)&(yy>=788)
B1,aB=unmix_composite(B0,skinB,NEW,reg)
# top seam (y 788..806) and outer-hip bottom seams: blend new into old where both are skin
wt=smoothstep(788,806,yy)
outer=(xx<662)|(xx>982)
wb_=np.where(outer,1-smoothstep(1230,1250,yy),1.0)
w=(wt*wb_)[...,None]
B1=B0*(1-w)+B1*w
S(B1,D+'/stages2/B_t01.png')
if PRE:
    S(B1[820:1300,540:1120],D+'/r2/t01_b.png')
print('bare done')
