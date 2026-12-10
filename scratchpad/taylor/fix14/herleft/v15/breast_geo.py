import numpy as np
# surface (no nipple), centre of the ink line, herleft coordinates (breast faces image-left)
SURF=[(712.0,537.0),(708.5,540),(702.0,544),(696.0,548),(690.5,552),(685.2,556),(680.0,560),(675.6,564),(672.2,568),
      (669.8,572),(668.2,576),(667.2,580),(666.6,585),(666.3,592),(666.3,600),(666.5,606),(666.8,611),(667.2,615),
      (667.8,620),(668.6,624),(669.6,628),(670.8,632),(672.2,636),(674.0,639.6),(676.3,642.3)]
def surf_x(y):
    ys=np.array([p[1] for p in SURF]); xs=np.array([p[0] for p in SURF])
    from scipy.interpolate import CubicSpline
    return CubicSpline(ys,xs)(y)
def nipple_curve(yc=571.0, half=4.0, height=3.9, areola_half=11.0, puff=0.6):
    """full contour: surface with the areola puff and the nipple bump, as dense (x,y) points ordered top->bottom"""
    from scipy.interpolate import CubicSpline
    ys=np.array([p[1] for p in SURF]); xs=np.array([p[0] for p in SURF])
    cs=CubicSpline(ys,xs)
    # arc-length parametrisation of the surface
    yy=np.arange(ys[0],ys[-1]+1e-6,0.05); xx=cs(yy)
    seg=np.hypot(np.diff(xx),np.diff(yy)); s=np.concatenate([[0],np.cumsum(seg)])
    i0=np.argmin(np.abs(yy-yc)); s0=s[i0]
    tx=np.gradient(xx); ty=np.gradient(yy); nrm=np.hypot(tx,ty); tx/=nrm; ty/=nrm
    nx,ny=ty,-tx   # left normal (outward, toward image-left / up)
    if nx[i0]>0: nx,ny=-nx,-ny
    u=s-s0
    off=np.where(np.abs(u)<areola_half,puff*np.clip(1-(u/areola_half)**2,0,1)**1.5,0.0)
    bump=np.where(np.abs(u)<half,height*np.clip(1-(u/half)**2,0,1)**0.6,0.0)
    o=off+bump
    X=xx+nx*o; Y=yy+ny*o
    return np.stack([X,Y],1), u, (xx,yy,nx,ny)
