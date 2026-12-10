# t06d (clean pre-freckle stage): feet.
# 1. Her-left outer forefoot (604-668, 2304-2380): the lighter block beside the heel and the outer lobe are skin that the
#    clothed image shows beside the flip-flop strap (exposed -> tan, as on her-right). Repaint them tan (smooth field
#    from the surrounding tan). The pale strap mark stays only under the strap's footprint (clothed strap mask eroded
#    2 px, smoothed), with a ~1 px AA edge.
# 2. Her-right outer lobe (1034-1052, 2340-2380): pale in the clothed but tan in the bare -> clothed := bare (tan).
# 3. Her-right outer heel (995-1035, 2362-2398): faint ghost outline of the removed wedge in the clothed skin -> bare skin.
#    Small dark tick at (1002-1005, 2384-2390) + bright halo pixels on the outline, both images -> skin.
# Clothed: where it shows the same skin as the old bare (|C-B|<=40) it takes the new bare; strap-edge AA pixels are
# unmixed against the nearest strap colour (only their skin share changes).
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from scipy.ndimage import gaussian_filter, distance_transform_edt
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t06c.png'); C=L(D+'/stages2/C_t06c.png')
BGc=np.array([203,202,202.])
def mblur(img,m,s):
    w=gaussian_filter(m.astype(np.float32),s); out=np.stack([gaussian_filter(img[...,k]*m,s) for k in range(3)],-1)
    return out/np.maximum(w,1e-4)[...,None], w
lu=lambda a: 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
out=B.copy()
dC0=np.abs(C-B).max(2)
# ---------------- 1 ----------------
x0,x1,y0,y1=596,700,2296,2400
sl=(slice(y0,y1),slice(x0,x1)); im=B[sl]; dz=dC0[sl]
l=lu(im); bg=np.abs(im-BGc).max(2)<8
ink=l<100
inkd=cv2.dilate(ink.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
rim=(im[...,2]>im[...,0]-25)&(l>100); rim=cv2.dilate(rim.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
skin=~bg&~inkd&~rim
yy,xx=np.mgrid[y0:y1,x0:x1]
box=(xx>=604)&(xx<=668)&(yy>=2304)&(yy<=2380)
light=(l>150)|(im[...,1]/np.maximum(im[...,0],1)>0.72)
strap=((dz>40)&~bg).astype(np.uint8)
strap=cv2.morphologyEx(strap,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
Ss=gaussian_filter(cv2.erode(strap,np.ones((5,5),np.uint8)).astype(np.float32),1.0)
Ss[(yy<2324)|(xx>641)]=0                       # the strap's thin top end at the ankle leaves no mark
zone=box&skin&(light|(Ss>0.05))
zone=cv2.dilate(zone.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&skin&box
tanpx=skin&~light&~zone
tanf,wc=mblur(im,cv2.erode(tanpx.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool),5.0)
tanf2,_=mblur(im,tanpx,14.0)
tanf=np.where((wc>0.04)[...,None],tanf,tanf2)
pale0=skin&light&(dz>40)&(l>170)               # the existing pale mark pixels under the strap
palef,wp=mblur(im,pale0,4.0); palef2,_=mblur(im,pale0,12.0)
palef=np.where((wp>0.05)[...,None],palef,palef2)
a=np.clip((Ss-0.35)/0.3,0,1)
new=a[...,None]*palef+(1-a[...,None])*tanf
reg=zone
res=im.copy(); res[reg]=new[reg]
edge=inkd&~ink&~bg&cv2.dilate(reg.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~reg
oldsk,_=mblur(im,skin,3.0); newsk,_=mblur(res,skin,3.0)
ls=lu(oldsk); al=np.clip((ls-l)/np.maximum(ls-20,1),0,1)
res[edge]=(im+(1-al)[...,None]*(newsk-oldsk))[edge]
out[sl]=res
# ---------------- 3 (tick) ----------------
for Y in range(2383,2391):
    for X in range(1001,1008):
        p=out[Y,X]; lp=lu(p)
        nearink=(lu(out[Y-1:Y+2,X-1:X+2])<60).any()
        ref=out[Y,999]
        if not nearink or lp>lu(ref): out[Y,X]=ref
S(out,D+'/stages2/B_t06d.png')
# ---------------- clothed ----------------
dB=out-B
garm=dC0>80
_,idx=distance_transform_edt(~garm,return_indices=True)
G=C[idx[0],idx[1]]
dd=G-B; ag=np.clip(((C-B)*dd).sum(2)/np.maximum((dd*dd).sum(2),1.0),0,1)
ag=np.where(dC0<=40,0.0,np.where(garm,1.0,ag))
C2=C+(1-ag)[...,None]*dB
# her-left box: every clothed skin pixel that is not strap / ink / strap-edge AA takes the new bare
lc=lu(C2); plum=(C[...,0]>C[...,1]+20)&(C[...,2]>C[...,1])&(lu(C)<150)
hard=(plum|(lu(C)<70)); hardd=cv2.dilate(hard.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
bxm=np.zeros(hard.shape,bool); bxm[2304:2381,604:669]=True
rimC=(C[...,2]>C[...,0]-25)&(lu(C)>100)
rimC=cv2.dilate(rimC.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
sk=bxm&~hardd&~rimC&isskin(out)
C2[sk]=out[sk]
# 2: her-right outer lobe and 3: ghost lines: clothed visible skin := bare skin
for (bx0,bx1,by0,by1) in ((1030,1056,2336,2382),(995,1035,2362,2398)):
    cs,bs=C2[by0:by1,bx0:bx1],out[by0:by1,bx0:bx1]
    both=isskin(cs)&isskin(bs)&(lu(cs)>120)&(np.abs(cs-bs).max(2)<70)
    both=cv2.erode(both.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)|(both&(np.abs(cs-bs).max(2)<30))
    cs[both]=bs[both]; C2[by0:by1,bx0:bx1]=cs
S(C2,D+'/stages2/C_t06d.png')
print('bare px changed',int((np.abs(out-B).max(2)>0.5).sum()),' clothed',int((np.abs(C2-C).max(2)>0.5).sum()))
