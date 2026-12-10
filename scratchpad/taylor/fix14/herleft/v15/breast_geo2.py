import numpy as np
from scipy.interpolate import CubicSpline
# surface (no nipple), centre of the ink line, herleft coords (breast faces image-left).
# apex (nipple) at y~575; the lower pole recedes gently so the nipple is the most forward point.
SURF=[(712.0,537.0),(708.5,540),(702.0,544),(696.0,548),(690.6,552),(685.6,556),(681.0,560),(676.9,564),(673.4,568),
      (670.6,572),(668.6,576),(667.7,580),(667.3,584),(667.4,588),(667.6,592),(668.0,597),(668.6,602),(669.4,608),
      (670.3,614),(671.2,620),(672.2,626),(673.3,631),(674.4,635),(675.6,638.5),(677.0,642.3)]
def surf_x(y):
    ys=np.array([p[1] for p in SURF]); xs=np.array([p[0] for p in SURF])
    return CubicSpline(ys,xs)(y)
def nipple_curve(yc=575.0, half=5.0, height=3.0, areola_half=12.0, puff=0.7, expo=1.0):
    ys=np.array([p[1] for p in SURF]); xs=np.array([p[0] for p in SURF])
    cs=CubicSpline(ys,xs)
    yy=np.arange(ys[0],ys[-1]+1e-6,0.05); xx=cs(yy)
    seg=np.hypot(np.diff(xx),np.diff(yy)); s=np.concatenate([[0],np.cumsum(seg)])
    i0=np.argmin(np.abs(yy-yc)); s0=s[i0]
    tx=np.gradient(xx); ty=np.gradient(yy); nrm=np.hypot(tx,ty); tx/=nrm; ty/=nrm
    nx,ny=ty,-tx
    if nx[i0]>0: nx,ny=-nx,-ny
    u=s-s0
    off=np.where(np.abs(u)<areola_half,puff*np.clip(1-(u/areola_half)**2,0,1)**1.5,0.0)
    q=np.clip(1-(u/half)**2,0,1)
    bump=height*q**expo*(3-2*q) if expo=='s' else height*q**expo
    o=off+bump
    X=xx+nx*o; Y=yy+ny*o
    return np.stack([X,Y],1), u, (xx,yy,nx,ny)
