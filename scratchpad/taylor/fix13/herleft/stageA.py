import sys; sys.path.insert(0,'tools')
from lib import *
C=load(CLOTHED)
G=load('al/full__seedream-v5-pro-edit__0.png')
coef=np.load('w/colfit.npy')
Gc=G.copy()
for c in range(3): Gc[...,c]=G[...,c]*coef[c,0]+coef[c,1]
sk=skinness(G)[...,None]
Gm=G*(1-sk)+Gc*sk
save(Gm,'w/Gm.png')
BG=np.array([201,201,201],np.float32)
yy,xx=np.mgrid[0:H,0:W]

def sdist(curve, box):
    """unsigned distance + side sign (cross product) to dense curve within box"""
    x0,y0,x1,y1=box; c=resample(np.asarray(curve,np.float32),0.5)
    py,px=np.mgrid[y0:y1,x0:x1]; P=np.stack([px,py],-1).reshape(-1,1,2).astype(np.float32)
    d=np.linalg.norm(P-c[None],axis=2); i=d.argmin(1); dmin=d.min(1)
    t=np.gradient(c,axis=0)[i]; v=P[:,0]-c[i]
    side=np.sign(t[:,0]*v[:,1]-t[:,1]*v[:,0])
    return dmin.reshape(y1-y0,x1-x0), side.reshape(y1-y0,x1-x0)

# ---- A1 torso/arm gap ----
box=(815,740,880,910); x0,y0,x1,y1=box
tor=[(866.5,776),(860,785),(857.5,795),(854,805),(852,815),(849.5,825),(848.5,835),(848.5,845),(849.5,852),(852.5,862),(855.5,870),(858.5,877),(861,884)]
arm=line_center(C,745,905,lambda y:858 if y<780 else 861, 876, thr=90)
armc=smooth_curve(arm[:,:2],3)
tc=catmull(tor,12)
dT,sT=sdist(tc,box); dA,sA=sdist(armc,box)
sub=C[y0:y1,x0:x1].copy(); L=lum(sub); sat=sub.max(-1)-sub.min(-1)
light=(L>145)&(sat<40)
# side: torso is image-left of curve going downwards -> compute sign at a known torso point
def sideat(curve,pt):
    d,s=sdist(curve,(int(pt[0]),int(pt[1]),int(pt[0])+1,int(pt[1])+1)); return s[0,0]
st=sideat(tc,(830,820)); sa=sideat(armc,(830,820))
lefttor=(sT==st); leftarm=(sA==sa)
py=np.arange(y0,y1)[:,None]+np.zeros((1,x1-x0))
inrange=(py>=776)&(py<=884)
gap=(~lefttor)&leftarm&(dA>1.8)&inrange&(dT>1.2)
light2=((L>128)&(sat<70))|((sub[...,2]>sub[...,0]-40)&(L>110))
fillskin=light2&leftarm&(dA>2.0)&((lefttor&(dT>5.5))|(py<778))
fillskin=cv2.dilate(fillskin.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&leftarm&(dA>2.0)&((lefttor&(dT>5.5))|(py<778))
# row-wise extension of the skin just left of the old wedge, smoothed vertically
ext=sub.copy(); lightL=light&leftarm
for r in range(sub.shape[0]):
    cols=np.nonzero(fillskin[r])[0]
    if len(cols)==0: continue
    xl=cols.min()-2
    src=sub[r,max(0,xl-4):xl+1].mean(0)
    ext[r,cols]=src
for _ in range(2):
    eb=cv2.GaussianBlur(ext,(0,0),3.0); fm=cv2.GaussianBlur(fillskin.astype(np.float32),(0,0),3.0)[...,None]
    ext=np.where(fillskin[...,None],eb/np.maximum(fm,1e-3)*0+eb,ext)
fs=feather(fillskin,0.7)[...,None]
sub=sub*(1-fs)+ext*fs
# rim gradient inside torso curve (d<5.5): blend rim colour to skin
RIM=np.array([198,190,196],np.float32)
rimw=np.clip((5.5-dT)/2.5,0,1)*(lefttor&inrange&light&(dA>2)).astype(np.float32)
rimw=cv2.GaussianBlur(rimw,(0,0),0.6)
sub=sub*(1-rimw[...,None])+RIM*rimw[...,None]
# gap -> background
g=feather(gap,0.5)[...,None]; sub=sub*(1-g)+BG*g
C[y0:y1,x0:x1]=sub
# redraw torso back line (tapered ends) and re-stamp arm line
w=np.r_[np.linspace(1.2,3.6,4),np.full(len(tor)-8,3.6),np.linspace(3.6,1.4,4)]
lm=stroke(tc,np.interp(np.linspace(0,1,len(tc)),np.linspace(0,1,len(w)),w))
C=blend(C,INK,lm)
am=stroke(armc[(armc[:,1]>770)&(armc[:,1]<890)],3.4)
C=blend(C,INK,np.maximum(am*0.0,0)) # (arm line kept as is)

# ---- A2 navel piercing ----
# rebuild contour rows 852..932 from clean reference row profile
ref_y=850
cx=line_center(C,840,940,650,672,thr=80)
good=(cx[:,1]<858)|(cx[:,1]>926)
fit=np.polyfit(cx[good,1],cx[good,0],2)
for y in range(852,930):
    xc=np.polyval(fit,y)
    notch=1.6*np.exp(-0.5*((y-893)/4.5)**2)   # small navel dip
    xr=np.polyval(fit,ref_y); sh=xc+notch-xr
    for x in range(648,690):
        xs=x-sh; xi=int(np.floor(xs)); f=xs-xi
        C[y,x]=C[ref_y,xi]*(1-f)+C[ref_y,xi+1]*f
# navel crease (short brown interior stroke at the dip)
nc=stroke(catmull([(667.5,887),(669.5,893),(667.8,899)],10),[0.4,1.3,0.4])
C=blend(C,np.array([110,52,38],np.float32),nc*0.85)
def disc(cx_,cy_,rx,ry,ss=6):
    a=((xx-cx_)/rx)**2+((yy-cy_)/ry)**2
    return np.clip((1-a)*min(rx,ry)*1.2+0.5,0,1)
xc_b=np.polyval(fit,875)
# ball (silver) protruding from contour
bx,by,br=xc_b-1.8,875.0,2.8
ballO=disc(bx,by,br+0.9,br+0.9); ball=disc(bx,by,br,br)
C=blend(C,np.array([45,42,48],np.float32),ballO)
shade=np.clip(((xx-bx)*0.35+(yy-by)*0.55)/br,-1,1)
silver=np.stack([163-38*shade,161-38*shade,168-36*shade],-1)
C=blend(C,silver,ball)
C=blend(C,np.array([246,246,250],np.float32),disc(bx-1.2,by-1.3,1.0,1.0))
# gem bezel in lower navel, flush: vertical oval
gx,gy=np.polyval(fit,896)+1.2,896.5
bezO=disc(gx,gy,3.0,5.0); bez=disc(gx,gy,2.2,4.2); gem=disc(gx+0.2,gy,1.4,3.2)
C=blend(C,np.array([48,40,44],np.float32),bezO)
C=blend(C,np.array([170,168,176],np.float32),bez)
gsh=np.clip((yy-gy)/3.2,-1,1)
gemc=np.stack([196-50*gsh,32-14*gsh,29-10*gsh],-1)
C=blend(C,gemc,gem)
C=blend(C,np.array([255,200,200],np.float32),disc(gx-0.3,gy-1.8,0.6,0.9)*0.9)

# ---- A3 waistband wisps: take clean contour from Gm ----
w3=poly([(650,1022),(700,1022),(706,1078),(650,1078)])
w3=feather(w3>0.5,2.5); w3[:1016]=0
C=blend(C,Gm,w3)
# ---- A4 arm nub ----
w4=feather(poly([(850,934),(868,934),(868,956),(850,956)])>0.5,1.5)
C=blend(C,Gm,w4)
save(C,'w/C1a.png')
np.save('w/navelfit.npy',fit)
print('done')

# ---- A5 lower-back silhouette (arm back edge) ----
C=load('w/C1a.png')
Lc=lum(C)
pts=[]
for y in range(846,992):
    seg=Lc[y,915:962]; xs=np.nonzero(seg<60)[0]
    if len(xs)==0: continue
    # take the run nearest the expected line position
    xexp=948-(y-860)*0.12
    runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1)
    best=min(runs,key=lambda r:abs(915+r.mean()-xexp))
    pts.append((915+best.mean(),y))
pts=np.array(pts,np.float32)
fitc=np.polyfit(pts[:,1],pts[:,0],3)
ys=np.arange(846,992); cxs=np.polyval(fitc,ys)
for y,cx in zip(ys,cxs):
    x0=int(np.floor(cx+1.9))
    for x in range(x0,min(int(cx)+12,975)):
        if y<896 and x>957: continue
        f=np.clip(x-(cx+1.9),0,1)
        C[y,x]=C[y,x]*(1-f)+BG*f
lm=stroke(np.c_[cxs,ys],3.5)
fade=np.ones_like(lm); fade[:852]=0; 
C=blend(C,INK,lm*np.clip((yy-846)/6,0,1)*np.clip((995-yy)/4,0,1))
save(C,'w/C1a.png')
print('A5 done')
# ---- A6 doubled breast-underside contour (clothed, below the hem) ----
C=load('w/C1a.png')
C=undouble(C,611,646,650,700,gap=16,rimw=3.5)
save(C,"w/C1a.png"); print("A6 done")
import subprocess
