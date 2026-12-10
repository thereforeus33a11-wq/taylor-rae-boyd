"""far-shin fork closed (far line starts solid from the near line), shin front outline lump below the knee smoothed"""
from common import *
from tools15 import *
from contour import redraw_contour
INKC=np.array(INK,np.float32)
def fork(img):
    pts=[(840.6,2045.5),(839.4,2049.5),(838.4,2053),(837.2,2057),(836.0,2061.3),(834.9,2065),(833.8,2069.5),(833.0,2073)]
    hw=lambda t: float(np.interp(t,[0,0.15,1],[1.0,1.3,1.25]))
    al=lambda t: float(np.interp(t,[0,0.8,1.0],[1.0,1.0,0.0]))
    return draw_stroke(img,pts,hw,lambda t:INKC,al)
def shin(img):
    S=[(782.5,1722),(786.5,1732),(790.5,1742),(794.0,1752),(797.0,1762),(799.6,1772),(802.0,1782),(804.0,1792)]
    Q=refine_centerline(img,S,search=2.5,sigma=8.0,thr=90)
    ctrl=[tuple(q) for q in Q[::8]]+[tuple(Q[-1])]
    print('shin ctrl',np.round(np.array(ctrl),1).tolist())
    import garm14 as gm
    P,tt=dense(ctrl); n=len(P)
    D,I=gm.signed_dist(P[:,0],P[:,1],(760,1700,830,1810))
    if D[1760,815]>0: D=-D
    zone=(I>2)&(I<n-3)&(D>-0.2)&(D<5)
    BG=np.array([201,201,202],np.float32)
    a=np.clip(1.8+0.5-D,0,1)
    new=BG*(1-a[...,None])+INKC*a[...,None]
    tI=np.where(I>=0,I/(n-1),0); wt=np.clip(tI*tt[-1]/6,0,1)*np.clip((1-tI)*tt[-1]/6,0,1)
    w=(zone*wt).astype(np.float32)[...,None]
    return img*(1-w)+new*w
for nm in ['b','c']:
    im=load('w/m13_%s.png'%nm)
    im=fork(im); im=shin(im)
    save(im,'w/m14_%s.png'%nm)
