import numpy as np, cv2
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CL=S+'/clean'; FX=CL+'/fix2'
FIN=S+'/new_body/detail/mouth/final_{}.png'
M2=CL+'/master_2x/final_{}_2x.png'
VARS=['E2_MB','E1_MB','E2_MA','E1_MA']
WL=np.array([0.299,0.587,0.114],np.float32)
def rd(p): return cv2.imread(p)[:,:,::-1].astype(np.float32)
def wr(p,a): cv2.imwrite(p,np.round(np.clip(a,0,255)).astype(np.uint8)[:,:,::-1])
def lum(a): return a@WL
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def width(img,scale,box):
    x0,y0,x1,y1=[v*scale for v in box]; a=img[y0:y1,x0:x1]
    gx=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3)/8
    g=np.hypot(gx,gy); k=int(5*scale)|1
    rng=cv2.dilate(a,np.ones((k,k)))-cv2.erode(a,np.ones((k,k)))
    sel=(rng>60)&(g>=cv2.dilate(g,np.ones((3,3))))&(g>5)
    w=rng[sel]/g[sel]/scale
    return float(np.median(w).round(2))
def bands(x):
    x=x-x.mean(); F=np.abs(np.fft.fftshift(np.fft.fft2(x)))**2
    h,w=x.shape; yy,xx=np.mgrid[-h//2:h-h//2,-w//2:w-w//2]; r=np.hypot(yy/(h/2),xx/(w/2))
    tot=F.sum(); return [round(F[(r>=a)&(r<b)].sum()/tot*100,2) for a,b in [(0,.125),(.125,.25),(.25,.5),(.5,1.5)]]
REG={'face':(820,230,1090,540),'outline/boots':(550,2550,1350,2900),'hands':(1480,1150,1800,1420),'belt':(700,1150,1150,1300),'hair':(700,120,1000,330),'torso':(700,700,1250,1200)}

def steep_field(L1, alpha=2.0, sig=0.8, cap=0.9, con=(10,28)):
    """Transition-steepening displacement field at 1x (warp sharpening, Arad & Gotsman style).
    Each pixel samples from x - alpha*grad(E)/Emax, where E is the edge strength: values on either side of an
    edge are pulled toward that side, so the ramp narrows; the edge's middle (E peak) does not move; no new values
    (bilinear resampling of existing ones), so no ringing. Gated off on faint shading (local range < con)."""
    Ls=cv2.GaussianBlur(L1,(0,0),sig)
    gx=cv2.Sobel(Ls,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(Ls,cv2.CV_32F,0,1,ksize=3)/8
    E=cv2.GaussianBlur(np.hypot(gx,gy),(0,0),0.7)
    ex=cv2.Sobel(E,cv2.CV_32F,1,0,ksize=3)/8; ey=cv2.Sobel(E,cv2.CV_32F,0,1,ksize=3)/8
    Em=cv2.dilate(E,np.ones((5,5),np.uint8))+2.0
    k5=np.ones((5,5),np.uint8)
    rng=cv2.dilate(L1,k5)-cv2.erode(L1,k5)
    g=ss(rng,*con)
    dx=-alpha*ex/Em*g; dy=-alpha*ey/Em*g
    m=np.hypot(dx,dy); s=np.minimum(1,cap/np.maximum(m,1e-6))
    return dx*s, dy*s

def warp(img, dx, dy):
    h,w=img.shape[:2]
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    return cv2.remap(img,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)

def usm2(o2, L1, amt=0.6, s=1.6, con=(10, 28), k=5):
    """1x-scale clamped unsharp mask done on the 2x: a 1x-scale detail lift (sigma 0.8 at 1x), held inside each
    pixel's local min/max (5x5 at 2x = about 3x3 at 1x) so it cannot overshoot (no halos, no ringing); only where
    the art has real local contrast (1x local range >= con), so flat skin and cloth noise are not lifted."""
    k5 = np.ones((5, 5), np.uint8)
    g = ss(cv2.dilate(L1, k5) - cv2.erode(L1, k5), *con)
    g2 = cv2.resize(g, (o2.shape[1], o2.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None]
    kk = np.ones((k, k), np.uint8)
    lo = cv2.erode(o2, kk); hi = cv2.dilate(o2, kk)
    return np.clip(o2 + amt * g2 * (o2 - cv2.GaussianBlur(o2, (0, 0), s)), lo, hi)
