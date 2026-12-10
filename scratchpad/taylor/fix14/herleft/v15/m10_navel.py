"""navel in profile: a soft rounded notch in the belly contour (same weight as the contour), piercing kept:
ball on the upper rim, bar through the notch, red gem below."""
from common import *
from contour import redraw_contour
from tools15 import draw_stroke
PTS=[(667.0,862),(667.05,868),(667.1,874),(667.3,878.5),(668.1,882.2),(669.6,885.2),(671.0,887.6),(671.5,889.2),
     (670.9,890.8),(669.5,892.6),(668.0,894.6),(667.1,897.0),(666.8,900.5),(666.8,905),(666.6,910),(666.4,915)]
def navel(img):
    src=img.copy()
    r,mk=redraw_contour(img,PTS,1.3,inside_pt=(686,890),ref_frac=(0.0,0.14),rmax=9.0,taper=(5,5),log=False,rim=False,return_masks=True)
    # rim band template (colour vs distance from the line centre) from the straight contour above and below
    L=lum(src); rows=list(range(856,874))+list(range(904,916)); ds=np.arange(0,10.01,0.25); acc=[]
    for y in rows:
        row=L[y,655:690]; d=np.where(row<100)[0]
        xc=np.sum((655+d)*(255-row[d]))/np.sum(255-row[d])
        xs=np.arange(655,700); acc.append(np.stack([np.interp(xc+ds,xs,src[y,655:700,c]) for c in range(3)],-1))
    T=np.median(np.array(acc),0)
    D=-mk['D']; z=mk['zone']|((D>0)&(D<10)&box(660,868,700,912))
    din=np.clip(D,0,10)
    Tm=np.stack([np.interp(din,ds,T[:,c]) for c in range(3)],-1)
    w=np.clip((9.5-din)/2.0,0,1)*(D>1.3)*box(662,855,700,921)
    # taper the template in at the curve ends (rows where the line is straight anyway)
    r=r*(1-w[...,None])+Tm*w[...,None]
    a=np.clip(1.3+0.5-np.abs(mk['D']),0,1)*mk['zone']
    r=r*(1-a[...,None])+np.array(INK,np.float32)*a[...,None]
    # piercing sprites from the source: ball (upper rim) and gem (below the notch)
    ball=((xx-664.6)**2+(yy-879.4)**2)<=3.9**2
    gem=(((xx-666.9)/3.6)**2+((yy-898.0)/4.1)**2)<=1.0
    for m in (ball,gem):
        w=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.5)
        w=np.where(dil(m,1),np.maximum(w,m.astype(np.float32)),0)
        # do not carry the old chevron ink: only sprite pixels that are not the old notch line
        r=r*(1-w[...,None])+src*w[...,None]
    # the bar: thin silver line from the ball through the notch to the gem
    r=draw_stroke(r,[(665.6,883.0),(666.3,888.5),(666.8,894.2)],lambda t:0.45,lambda t:np.array([168,170,178],np.float32),lambda t:0.85)
    return r
b=load('w/m9_b.png'); c=load('w/m9_c.png')
save(navel(b),'w/m10_b.png'); save(navel(c),'w/m10_c.png')
