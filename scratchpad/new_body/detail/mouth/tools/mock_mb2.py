# ROUGH preview of the MB method in the spec: one displacement field (vertical, per column) warps T5's own
# line, lips, shading AND both fangs (fangs shear with the lip); flick and tail are the only new strokes.
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geom
S=sys.argv[1]; OUT=sys.argv[2]; SS=8
img=np.array(Image.open(S+'/new_body/detail/v4/T8_E2.png').convert('RGB')).astype(float)
X0,Y0,X1,Y1=900,410,1002,472
crop=img[Y0:Y1,X0:X1]; H,W=crop.shape[:2]
up=crop.repeat(SS,0).repeat(SS,1)
Hu,Wu=up.shape[:2]
yy,xx=np.mgrid[0:Hu,0:Wu].astype(float)
X=X0+(xx+0.5)/SS-0.5; Y=Y0+(yy+0.5)/SS-0.5
def field(x):
    if x<geom.XL: return geom.delta(geom.XL)*max(0,1-(geom.XL-x)/4)
    if x>geom.XR: return geom.delta(geom.XR)*max(0,1-(x-geom.XR)/5)
    return geom.delta(x)
xs=X[0]; d=np.array([field(x) for x in xs]); yc=np.array([geom.yA(min(max(x,geom.XL),geom.XR)) for x in xs])
t=Y-yc[None,:]
w=np.where(t<-7,np.clip(1-(-7-t)/4,0,1),np.where(t>20,np.clip(1-(t-20)/5,0,1),1.0))
srcY=Y-d[None,:]*w
sy=(srcY-Y0)*SS+(SS-1)/2.0; sx=xx
warp=np.stack([ndi.map_coordinates(up[...,k],[sy,sx],order=0,mode='nearest') for k in range(3)],2)
down=warp.reshape(H,SS,W,SS,3).mean((1,3))
out=down.copy()
# new strokes: his-right tail 912.5->XT and his-left flick XR->XE, in T5 line colours, painted at 8x then averaged
def stroke(x0,x1,ycf,wf,cf,af):
    acc=np.zeros((Hu,Wu)); col=np.zeros((Hu,Wu,3))
    for j in range(Wu):
        x=X[0,j]
        if x<x0-1 or x>x1+1: continue
        xc=min(max(x,x0),x1); yv=ycf(xc); sg=max(wf(xc),0.5)/2.355
        endf=np.clip(1-max(x0-x,x-x1),0,1)
        a=af(xc)*endf*np.exp(-0.5*((Y[:,j]-yv)/sg)**2)
        acc[:,j]=a; col[:,j]=cf(xc)
    A=acc.reshape(H,SS,W,SS).mean((1,3))[...,None]; Cc=(col*acc[...,None]).reshape(H,SS,W,SS,3).sum((1,3))/np.maximum(acc.reshape(H,SS,W,SS).sum((1,3))[...,None],1e-6)
    return A,Cc
def lerpc(x,xa,ca,xb,cb):
    t=np.clip((x-xa)/(xb-xa),0,1); return np.array(ca)*(1-t)+np.array(cb)*t
A,Cc=stroke(geom.XR-1.0,geom.XE,geom.yB,lambda x: np.interp(x,[geom.XR-1,geom.XR+1,geom.XE],[2.6,2.4,0.8]),
            lambda x: lerpc(x,geom.XR,(0x5F,0x4F,0x47),geom.XE,(0x8A,0x6E,0x64)),lambda x: np.interp(x,[geom.XR-1,geom.XE-0.5,geom.XE],[0.95,0.8,0.35]))
out=out*(1-A)+Cc*A
A,Cc=stroke(geom.XT,geom.XL+0.5,lambda x: geom.yB(x),lambda x: np.interp(x,[geom.XT,geom.XL+0.5],[0.7,2.4]),
            lambda x: (0x75,0x49,0x42),lambda x: np.interp(x,[geom.XT,geom.XL+0.5],[0.35,0.9]))
out=out*(1-A)+Cc*A
# smirk dimple
yy1,xx1=np.mgrid[Y0:Y1,X0:X1].astype(float)
r=((xx1-(geom.XE+1.2))/2.2)**2+((yy1-(geom.yB(geom.XE)+2.4))/3.8)**2
a=(0.28*np.exp(-r*1.8)*(xx1>geom.XE-1))[...,None]
out=out*(1-a)+np.array([0xD8,0xA8,0x9C])*a
res=img.copy(); res[Y0:Y1,X0:X1]=np.clip(out,0,255)
tag=os.environ.get('MB_TAG','MBw')
Image.fromarray(res.astype('uint8')).save(OUT+'/%s_full.png'%tag)
# moved fang lock mask for tone stage: warp the fang masks with the same field
fl=np.load(os.path.join(os.path.dirname(OUT),'measure','fang_left_mask.npy')); fr=np.load(os.path.join(os.path.dirname(OUT),'measure','fang_right_mask.npy'))
F=np.zeros((H,W)); F[436-Y0:436-Y0+fl.shape[0],910-X0:910-X0+fl.shape[1]]=fl; F[428-Y0:428-Y0+fr.shape[0],968-X0:968-X0+fr.shape[1]]=np.maximum(F[428-Y0:428-Y0+fr.shape[0],968-X0:968-X0+fr.shape[1]],fr)
Fu=F.repeat(SS,0).repeat(SS,1); Fw=ndi.map_coordinates(Fu,[sy,sx],order=0,mode='nearest').reshape(H,SS,W,SS).mean((1,3))
full=np.zeros(img.shape[:2]); full[Y0:Y1,X0:X1]=Fw; np.save(OUT+'/%s_fanglock.npy'%tag,full>0.3)
print('done')
