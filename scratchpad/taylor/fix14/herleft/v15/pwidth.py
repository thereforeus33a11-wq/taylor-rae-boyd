"""perpendicular ink width at points on a line (subpixel profile integral)"""
from common import *
from scipy.ndimage import map_coordinates, gaussian_filter
def width_at(img,x,y,r=7):
    L=lum(img).astype(np.float32)
    # snap to darkest within 3px
    win=L[y-3:y+4,x-3:x+4]; j,i=np.unravel_index(np.argmin(win),win.shape); x+=i-3; y+=j-3
    # orientation via structure tensor of smoothed L
    Ls=gaussian_filter(L,1.5); gy,gx=np.gradient(Ls)
    sl=np.s_[y-4:y+5,x-4:x+5]
    Jxx=(gx[sl]**2).sum(); Jyy=(gy[sl]**2).sum(); Jxy=(gx[sl]*gy[sl]).sum()
    th=0.5*np.arctan2(2*Jxy,Jxx-Jyy)   # dominant gradient direction = normal
    nx,ny=np.cos(th),np.sin(th)
    t=np.arange(-r,r+0.01,0.25)
    prof=map_coordinates(L,[y+t*ny,x+t*nx],order=1)
    ends=np.r_[prof[:4],prof[-4:]]
    bg=np.median(ends); ink=min(prof.min(),20)
    cov=np.clip((bg-prof)/max(bg-ink,1),0,1)
    return round(float(cov.sum()*0.25),2), int(prof.min()), (x,y)
if __name__=='__main__':
    import sys
    imgs=[load(p) for p in sys.argv[1].split(',')]
    for s in sys.argv[2:]:
        x,y=[int(v) for v in s.split(',')]
        print(s, [width_at(im,x,y)[:2] for im in imgs])
