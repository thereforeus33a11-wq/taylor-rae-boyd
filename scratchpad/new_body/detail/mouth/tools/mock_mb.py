# ROUGH geometry preview for MB (not the build): checks the expression read of the spec's path numbers.
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geom
S=sys.argv[1]; OUT=sys.argv[2]
img=np.array(Image.open(S+'/new_body/detail/v4/T8_E2.png').convert('RGB')).astype(float)
X0,Y0,X1,Y1=898,408,1006,472
crop=img[Y0:Y1,X0:X1].copy(); H,W=crop.shape[:2]
L=crop.mean(2)
fl=np.load(os.path.join(os.path.dirname(OUT),'measure','fang_left_mask.npy'))
fr=np.load(os.path.join(os.path.dirname(OUT),'measure','fang_right_mask.npy'))
FL=np.zeros((H,W),bool); FL[436-Y0:436-Y0+fl.shape[0],910-X0:910-X0+fl.shape[1]]=fl
FR=np.zeros((H,W),bool); FR[428-Y0:428-Y0+fr.shape[0],968-X0:968-X0+fr.shape[1]]=fr
FL=ndi.binary_dilation(FL,iterations=1); FR=ndi.binary_dilation(FR,iterations=1)
# old line mask
LM=np.zeros((H,W),bool)
for x in range(911,993):
    yc=geom.yA(min(max(x,913),990)); 
    for y in range(int(yc-3),int(yc+4)):
        sk=np.median(L[int(yc)-12-Y0:int(yc)-6-Y0,x-X0])
        if L[y-Y0,x-X0]<sk-12: LM[y-Y0,x-X0]=True
LM=ndi.binary_dilation(LM,iterations=1)
hole=FL|FR|LM
# fill hole by normalized convolution (iterated widening)
base=crop.copy(); known=(~hole).astype(float)
for sg in (1.5,3,6):
    num=np.stack([ndi.gaussian_filter(crop[...,k]*known,sg) for k in range(3)],2); den=ndi.gaussian_filter(known,sg)[...,None]
    fillv=num/np.maximum(den,1e-6)
    m=hole&(den[...,0]>0.15)&(base.sum(2)<0) # never
    base=np.where((hole[...,None])&(den>0.15)&(known[...,None]==0),fillv,base)
    known=np.maximum(known,(den[...,0]>0.15)*1.0)
# grain
rng=np.random.default_rng(7); base=np.where(hole[...,None],base+rng.normal(0,1.6,(H,W,1)),base)
# vertical/horizontal warp of base band
yy,xx=np.mgrid[0:H,0:W].astype(float); X=xx+X0; Yg=yy+Y0
srcx=X.copy(); srcy=Yg.copy()
for j in range(W):
    xn=X[0,j]
    if xn<905 or xn>1000: continue
    if xn>geom.STRETCH[0]: xo=geom.old_from_new(min(xn,geom.XE)) if xn<=geom.XE else xn-(geom.XE-990.5)*max(0,1-(xn-geom.XE)/5)
    else: xo=xn
    d=geom.yB(min(xn,geom.XE))-geom.yA(min(max(xo,913),990)) if xn<=geom.XE else (geom.yB(geom.XE)-geom.yA(990))*max(0,1-(xn-geom.XE)/5)
    yc=geom.yA(min(max(xo,913),990))
    for i in range(H):
        y=Yg[i,j]; t=y-yc
        w=1.0 if -5<=t<=11 else max(0.0,1-((-5-t) if t<-5 else (t-11))/5)
        # horizontal fade at mouth ends
        srcy[i,j]=y-d*w; srcx[i,j]=xn+(xo-xn)*w
warped=np.stack([ndi.map_coordinates(base[...,k],[srcy-Y0,srcx-X0],order=1,mode='nearest') for k in range(3)],2)
out=warped.copy()
# paste fangs (whole px) below new line
FL0=np.zeros((H,W),bool); FL0[436-Y0:436-Y0+fl.shape[0],910-X0:910-X0+fl.shape[1]]=fl
FR0=np.zeros((H,W),bool); FR0[428-Y0:428-Y0+fr.shape[0],968-X0:968-X0+fr.shape[1]]=fr
def paste(mask,dx,dy):
    ys,xs=np.where(mask)
    for y,x in zip(ys,xs):
        ny,nx=y+dy,x+dx
        if ny+Y0 >= geom.yB(nx+X0)-1.0: out[ny,nx]=crop[y,x]
paste(FL0,-1,-5); paste(FR0,1,int(os.environ.get('MB_FDY',-2)))
# new line stroke
def col(x):
    pts=[(912,(0x75,0x49,0x42)),(930,(0x80,0x4B,0x3F)),(950,(0x7C,0x5E,0x4F)),(966,(0x8A,0x72,0x68)),(980,(0x66,0x52,0x4A)),(995,(0x6E,0x56,0x4C))]
    xs=[p[0] for p in pts]; return np.array([np.interp(x,xs,[p[1][k] for p in pts]) for k in range(3)])
def width(x):
    return np.interp(x,[911.5,914,920,930,937,941,946,948,953,956,969,972,990,992,geom.XE],[1.0,2.8,3.2,2.4,2.2,1.4,1.6,2.6,2.6,2.0,2.2,2.6,2.6,2.0,0.8])
def opac(x):
    return np.interp(x,[911.5,913,937,939,944,947,953,955,968,971,994,994.8],[0.3,1,1,0.35,0.35,1,1,0.6,0.6,1,1,0.3])
for j in range(W):
    xn=X0+j
    if xn<911 or xn>995.5: continue
    yc=geom.yB(min(max(xn,911.5),geom.XE))
    if xn<912.5: yc=geom.yB(912.5)+0.05*(912.5-xn)
    sg=width(xn)/2.355; c=col(xn); o=opac(xn)
    for i in range(H):
        a=o*np.exp(-0.5*((Yg[i,j]-yc)/sg)**2)
        if a>0.01: out[i,j]=out[i,j]*(1-a)+c*a
# smirk dimple: soft crescent outside the flick
for i in range(H):
    for j in range(W):
        x=X0+j; y=Y0+i
        dx_=(x-(geom.XE+1.5))/2.6; dy_=(y-(geom.yB(geom.XE)+2.0))/4.2
        r=dx_*dx_+dy_*dy_
        if r<1.6 and x>geom.XE-1:
            a=0.30*np.exp(-r*1.8)
            out[i,j]=out[i,j]*(1-a)+np.array([0xD8,0xA8,0x9C])*a
res=img.copy(); res[Y0:Y1,X0:X1]=np.clip(out,0,255)
Image.fromarray(res.astype('uint8')).save(OUT+'/'+os.environ.get('MB_TAG','MB')+'_rough_full.png')
def sheet(name,box,s):
    a=Image.fromarray(img.astype('uint8')).crop(box); b=Image.fromarray(res.astype('uint8')).crop(box)
    w,h=a.size; R=Image.NEAREST if s>=4 else Image.LANCZOS
    sh=Image.new('RGB',(w*s*2+8,h*s),(40,40,40)); sh.paste(a.resize((w*s,h*s),R),(0,0)); sh.paste(b.resize((w*s,h*s),R),(w*s+8,0)); sh.save(OUT+'/'+name)
sheet(os.environ.get('MB_TAG','MB')+'_rough_1x.png',(780,220,1160,560),1); sheet(os.environ.get('MB_TAG','MB')+'_rough_2x.png',(840,300,1080,520),2); sheet(os.environ.get('MB_TAG','MB')+'_rough_4x.png',(895,405,1005,470),4); sheet(os.environ.get('MB_TAG','MB')+'_rough_8x.png',(905,418,1000,462),8)
