import sys, cv2
from lib import *
src,dst=sys.argv[1],sys.argv[2]
a=load(src).astype(float); o=a.copy()
X0,Y0,X1,Y1=898,518,992,588          # working box around the old logo
DX,DY=-40,12
DGAP=int(sys.argv[3]) if len(sys.argv)>3 else 4
sub=a[Y0:Y1,X0:X1]
redness=sub[...,0]-0.5*(sub[...,1]+sub[...,2])
mask=(redness>18)
# keep only components inside the logo bbox (exclude collar red at top-left and anything else)
n,lab,st,cen=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
keep=np.zeros_like(mask)
for i in range(1,n):
    x,y,w,h,ar=st[i]
    gx,gy=x+X0,y+Y0
    if gx>=903 and gy>=523 and gx+w<=987 and ar>=3: keep|=(lab==i)
mask=keep
mdil=cv2.dilate(mask.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0
# background under the logo: smooth plane fit to the surrounding shirt white (excludes grey side plane and collar)
Lsub=lum(sub)
yy_,xx_=np.mgrid[Y0:Y1,X0:X1]
def xg(y): return 991-0.25*(y-540)
white=(~mdil)&(Lsub>215)&(xx_<xg(yy_)-2)&(redness<10)
A_=np.stack([np.ones(white.sum()),xx_[white],yy_[white],xx_[white]**2,yy_[white]**2,xx_[white]*yy_[white]],1)
bgfit=np.zeros_like(sub)
for c in range(3):
    coef,_,_,_=np.linalg.lstsq(A_,sub[...,c][white],rcond=None)
    bgfit[...,c]=coef[0]+coef[1]*xx_+coef[2]*yy_+coef[3]*xx_**2+coef[4]*yy_**2+coef[5]*xx_*yy_
print('bg fit sample',hexc(bgfit[30,40]),'resid',np.abs(sub[white]-bgfit[white]).mean())
inplane=(xx_<xg(yy_)-1)
bg=np.where((mdil&inplane)[...,None],bgfit,sub)
RED=np.median(sub[(redness>95)],axis=0); print('logo red',hexc(RED))
# alpha unmixing along bg->red
d=RED[None,None,:]-bg
alpha=np.clip(((sub-bg)*d).sum(2)/np.maximum((d*d).sum(2),1),0,1)
alpha[~mdil]=0
# separate JIM'S / DELIVERY by component centroid
n,lab,st,cen=cv2.connectedComponentsWithStats((alpha>0.08).astype(np.uint8),8)
deliv=np.zeros_like(mask)
for i in range(1,n):
    top=st[i][1]+Y0
    # JIM'S letters start above y 545, DELIVERY letters start at y>=553
    if top>=548: deliv|=(lab==i)
    print('comp',i,'x',st[i][0]+X0,'top',top,'w',st[i][2],'h',st[i][3],'deliv' if top>=548 else 'jims')
print('deliv comps px',deliv.sum())
aJ=alpha*(~deliv); aD=alpha*deliv
# 1) close the first E's bottom bar (old coords), slanted like the word
bar=poly_alpha([[(918.5,562.4),(926.8,563.9),(926.8,566.1),(918.5,564.6)]],(X0,Y0,X1,Y1))
aD=np.maximum(aD,bar)
# 2) vertical shear of DELIVERY so its baseline runs parallel to JIM'S (stems stay vertical)
S=4; H,W=aD.shape
up=cv2.resize(aD,(W*S,H*S),interpolation=cv2.INTER_CUBIC)
up=np.clip((up-0.5)*1.3+0.5,0,1)
k=np.tan(np.radians(float(sys.argv[4]) if len(sys.argv)>4 else 5.0))
out=np.zeros_like(up)
yy=np.arange(H*S,dtype=np.float32)
for xc in range(W*S):
    gx=(xc+0.5)/S+X0
    sh=(gx-906)*k*S            # raise right side
    srcy=yy+sh
    out[:,xc]=np.interp(srcy,yy,up[:,xc],left=0,right=0)
aD2=np.array(Image.fromarray((out*255).astype(np.uint8)).resize((W,H),Image.LANCZOS),float)/255
aD2=np.clip(aD2,0,1)
# shift DELIVERY down 1 px to keep a small gap under JIM'S
aD2=np.roll(aD2,DGAP,axis=0)
anew=np.clip(np.maximum(aJ,aD2),0,1)
gaps=[]
for xc in range(aJ.shape[1]):
    jy=np.nonzero(aJ[:,xc]>0.3)[0]; dy_=np.nonzero(aD2[:,xc]>0.3)[0]
    if len(jy) and len(dy_):
        dyb=dy_[dy_>jy.min()]
        if len(dyb): gaps.append((xc+X0, int(dyb.min()-jy.max()-1)))
print('min gap per x (old x, px):', sorted(gaps,key=lambda t:t[1])[:6])
print('left gap', [g for g in gaps if g[0]<915][:5])
# 3) erase old logo (inpainted shirt) and paste at new place
o[Y0:Y1,X0:X1]=np.where((mdil&inplane)[...,None],bg,o[Y0:Y1,X0:X1])
# guard: leave grey side-shadow plane (x>985) untouched
o[Y0:Y1,986:X1]=a[Y0:Y1,986:X1]
tgt=o[Y0+DY:Y1+DY,X0+DX:X1+DX]
A=anew[...,None]
o[Y0+DY:Y1+DY,X0+DX:X1+DX]=A*RED+(1-A)*tgt
np.save('logo_alpha.npy',anew)
save(o,dst)
