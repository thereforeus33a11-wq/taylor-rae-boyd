from common14 import *
C,B=stage_load('s3')
same=np.abs(C-B).max(2)<2
def both(fn,region):
    """apply fn to C; apply to B only if region pixels are shared"""
    global C,B
    y0,y1,x0,x1=region
    rc,_=fn(C); 
    assert same[y0:y1,x0:x1].all(), 'region not shared'
    C[y0:y1,x0:x1]=rc[y0:y1,x0:x1]; B[y0:y1,x0:x1]=rc[y0:y1,x0:x1]
# elbow (her left, inner outline)
both(lambda im: reline_v(im,756,812,632,width=3.0,inside='left',k=21,half=5),(750,818,615,650))
# knee outer outline
both(lambda im: reline_v(im,1662,1736,632,width=3.7,inside='right',k=21,half=5),(1655,1742,615,650))
stage_save('s4',C,B)
# knee crease: pale wedge where crease meets band
for img in (C,B):
    bx=box(638,1698,654,1728)
    pw=bx&(lum(img)>160)&(img[...,0]-img[...,2]>4)&(img[...,1]>135)&(img[...,0]>182)
    img[:]=neighbor_fill(img,dil(pw,1)&bx&(img[...,0]-img[...,2]>-5),r=1,excl=None)
    print('kneewedge',pw.sum())
stage_save('s4',C,B)
# knee band: even band/skin boundary (smooth fields), then a tapered crease end
bm=isband(C); old=boundary_x(bm,1670,1770,628,662,'left')
yy=np.arange(1670,1770); sel=~((yy>=1700)&(yy<1735))
cf=np.polyfit(yy[sel],old[sel],2); bnd=np.polyval(cf,yy)
n=len(yy); r=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/8.0,0,1); bnd=old*(1-r)+bnd*r
prot=dil(lum(C)<120,3)&box(615,1660,640,1780)
r_,o_=repaint_band_edge(C,1670,1770,628,662,'left',bnd,strip=4,soft=1.6,sigma=4,protect=prot)
print(np.round(o_[::6],1)); print(np.round(bnd[::6],1))
assert same[1660:1780,615:670].all()
C[1660:1780,615:670]=r_[1660:1780,615:670]; B[1660:1780,615:670]=r_[1660:1780,615:670]
for img in (C,B):
    bx=box(641,1699,660,1722)
    sk=img[1725:1735,650:660].reshape(-1,3).mean(0)
    dirty=bx&~isband(img)&((np.abs(img-sk).max(2)>14))
    Sf,_=smooth_field(img,box(636,1690,668,1735)&~isband(img)&(lum(img)>120)&~dirty,4)
    img[dirty]=Sf[dirty]
    cov=stroke_cov([(655.9,1685),(653.8,1691),(651.6,1700),(649.6,1707),(647.6,1713)],[2.2,2.1,1.9,1.3,0.4])
    paint(img,cov,(66,30,22))
stage_save('s4',C,B)
