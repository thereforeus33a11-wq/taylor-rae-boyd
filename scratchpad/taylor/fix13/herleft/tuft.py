"""Procedural soft pubic tuft (spec 8b): fine tapered cream wisps along the front contour, same layer for clothed and bare."""
import sys; sys.path.insert(0,'tools')
from lib import *
rng=np.random.default_rng(81204)
Kb=load('w/Kb_pale.png')
p=outer_center(Kb,1030,1186,648,712)
co=np.polyfit(p[:,1],p[:,0],4); xc=lambda y: np.polyval(co,y); dxc=lambda y: np.polyval(np.polyder(co),y)
print('contour',[(y,round(float(xc(y)),1)) for y in (1040,1080,1120,1160,1180)])
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def wy(y): return sm(1040,1056,y)*(0.22+0.78*sm(1082,1100,y))*(1-sm(1148,1168,y))
strands=[]
N=0
while len(strands)<44 and N<20000:
    N+=1
    y0=rng.uniform(1040,1078) if len(strands)<6 else rng.uniform(1038,1166)
    if len(strands)>=6 and rng.random()>wy(y0): continue
    depth=rng.uniform(2.0,13.0) if y0>1085 else rng.uniform(1.5,6.0)
    x0=xc(y0)+depth
    tx,ty=dxc(y0),1.0; nrm=np.hypot(tx,ty); tx/=nrm; ty/=nrm
    base=np.arctan2(ty,tx)                       # contour tangent, pointing down
    th=base+np.deg2rad(rng.uniform(8,30))        # + = rotate toward -x (medially, toward the front contour)
    curl=np.deg2rad(rng.uniform(-2.5,3.5))
    L=rng.uniform(6,13)*(0.75 if y0<1085 else 1.0)
    n=12; pts=[]; x,y=x0,y0
    for i in range(n):
        pts.append((x,y)); step=L/(n-1)
        x+=step*np.cos(th); y+=step*np.sin(th); th+=curl
    pts=np.array(pts)
    out=xc(pts[:,1])-pts[:,0]
    if out.max()>5.0 or pts[:,1].max()>1176: continue
    strands.append((pts,rng.uniform(0.75,1.1),rng.uniform(0.7,0.95)))
print('strands',len(strands))
CORE=np.array([0xE4,0xD0,0xAA],np.float32); EDGE=np.array([0xC4,0xA8,0x86],np.float32)
edgeA=np.zeros((H,W),np.float32); coreA=np.zeros((H,W),np.float32)
for pts,w0,a in strands:
    wid=np.linspace(w0,0.18,len(pts))
    fade=np.linspace(1.0,0.55,len(pts))
    e=stroke(pts,wid+0.8)*0.6*a; c=stroke(pts,wid)*0.9*a
    edgeA=np.maximum(edgeA,e); coreA=np.maximum(coreA,c)
# faint soft haze for volume where the tuft is densest (inside the contour only)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
d_in=xx-xc(yy)
haze=0.2*np.clip(1-np.abs(d_in-6)/8,0,1)*sm(1084,1104,yy)*(1-sm(1140,1166,yy))*(d_in>1.5)
haze=cv2.GaussianBlur(haze,(0,0),1.5)
np.save('w/tuft.npy',np.stack([haze,edgeA,coreA],0).astype(np.float16))
def apply_tuft(img):
    T=np.load('w/tuft.npy').astype(np.float32); hz,eA,cA=T
    o=img*(1-hz[...,None])+CORE*hz[...,None]
    o=o*(1-eA[...,None])+EDGE*eA[...,None]
    o=o*(1-cA[...,None])+CORE*cA[...,None]
    return o
if __name__=='__main__':
    save(apply_tuft(load('w/Fb.png')),'w/Tb.png'); save(apply_tuft(load('w/Fc.png')),'w/Tc.png')
