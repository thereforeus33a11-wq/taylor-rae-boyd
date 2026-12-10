import numpy as np, cv2, json
from PIL import Image
from scipy import ndimage as ndi
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
T=np.asarray(Image.open(B+'test/T0.png').convert('RGB')).astype(np.float32)
H0,W0=T.shape[:2]
g=T.mean(2)
# ---------- masks
dark=g<45
lab,_=ndi.label(dark)
border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
bg=np.isin(lab,list(border))
fig=ndi.binary_fill_holes(~bg)
d=ndi.distance_transform_edt(fig)
sat=T.max(2)-T.min(2)
ringlike=(np.abs(g-170)<=4)&(sat<=4)&(d<10)
band=(fig&(d<=5.5))|(fig&ringlike)
lb_,_=ndi.label(band); keepb=set(np.unique(lb_[fig&(d<=1.5)]))-{0}
band=np.isin(lb_,list(keepb))
aa=ndi.binary_dilation(band)&fig&~band&(g>90)&(sat<=12)
band|=aa
inn=fig&~band
inn=ndi.binary_opening(inn,iterations=1)|(inn&(d>8))
YY,XX=np.mgrid[0:H0,0:W0]
# ---------- measurements
SKULL=159.3; CHIN=495.0; HEAD=CHIN-SKULL
SOLE=2436.5; YB=536.0; CX=830.5; Y0=490.0
TARGET=8.0
k=(SKULL+TARGET*HEAD-YB)/(SOLE-YB)
def s_of(y):
    t=np.clip((y-Y0)/(YB-Y0),0,1); return 1+(k-1)*(t*t*(3-2*t))
# ---------- head layer (rigid)
Hi=inn&(YY<Y0)
# hair-lock tips hanging below Y0 on the image-left (x<748)
lockzone=inn&(YY>=Y0)&(YY<534)&(XX<748)
labl,n=ndi.label(lockzone|Hi)
keep=set(np.unique(labl[Hi]))-{0}
Hi=np.isin(labl,list(keep))&(Hi|lockzone)
# head ring: ring pixels whose nearest interior pixel is in Hi
ring0=fig&~inn
_,(iy,ix)=ndi.distance_transform_edt(~inn,return_indices=True)
Hr=ring0&Hi[iy,ix]
# ---------- choker spikes / stud sprites
boxes={'Lout':(752,788,494,526),'Lin':(784,810,498,522),'stud':(820,846,500,525),'Rin':(860,893,498,522),'Rout':(891,926,494,526)}
STRAP=(782,897)
src=T.copy(); srcm=inn&~Hi
sprites=[]
inpaint_mask=np.zeros((H0,W0),np.uint8)
for name,(x0,x1,y0,y1) in boxes.items():
    box=(XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
    metal=box&inn&(g>55)
    metal=ndi.binary_opening(metal,iterations=1) if name!='stud' else metal
    lb,nn=ndi.label(metal); sizes=ndi.sum(metal,lb,range(1,nn+1))
    metal=lb==(1+int(np.argmax(sizes)))
    metal=ndi.binary_fill_holes(metal)
    m=ndi.binary_dilation(metal,iterations=3)&inn&~Hi
    ys,xs=np.where(m)
    sprites.append(dict(name=name,mask=m,cy=ys.mean(),cx=xs.mean()))
    instrap=m&(XX>=STRAP[0]-1)&(XX<=STRAP[1]+1)
    inpaint_mask|=instrap.astype(np.uint8)
    srcm&=~(m&~instrap)       # protruding part of outer spikes: drop from body
# inpaint strap under spikes
src8=np.clip(src,0,255).astype(np.uint8)
src8=cv2.inpaint(src8,(ndi.binary_dilation(inpaint_mask,iterations=1)).astype(np.uint8)*255,4,cv2.INPAINT_TELEA)
src=src8.astype(np.float32)
# extend colours outward from body interior so interpolation does not pull in ring/background
_,(ey,ex)=ndi.distance_transform_edt(~srcm,return_indices=True)
srcx=src[ey,ex]
# ---------- canvas
y_sole_new=YB+k*(SOLE-YB)
xs_in=np.where(inn.any(0))[0]; ys_in=np.where(inn.any(1))[0]
left_new=CX-k*(CX-xs_in.min()); right_new=CX+k*(xs_in.max()-CX)
bottom_new=YB+k*(ys_in.max()-YB)
RING=5
fig_w=right_new-left_new+2*RING
Hc=int(np.ceil(bottom_new+RING+52))
Wc=int(round(Hc*2/3)); Wc+=Wc%2
DX=int(round((Wc-fig_w)/2 - (left_new-RING)))
print('k',k,'sole_new',y_sole_new,'canvas',Wc,Hc,'DX',DX,'fig x',left_new+DX,right_new+DX)
# ---------- warp maps (output -> source)
Yo,Xo=np.mgrid[0:Hc,0:Wc].astype(np.float32)
x=Xo-DX; y=Yo
sy=s_of(y)
mx=np.where(y<YB, CX+(x-CX)/sy, CX+(x-CX)/k).astype(np.float32)
my=np.where(y<YB, y, YB+(y-YB)/k).astype(np.float32)
body=cv2.remap(srcx,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
body=np.clip(body,0,255)
alpha=cv2.remap(srcm.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
alpha=np.clip(alpha,0,1)
# ---------- sprites rigid at warped centres
spr_layer=np.zeros((Hc,Wc,3),np.float32); spr_a=np.zeros((Hc,Wc),np.float32)
place={}
for sp in sprites:
    s=s_of(sp['cy']); ncx=CX+s*(sp['cx']-CX)
    ox=int(round(ncx-sp['cx']))+DX
    ys,xs=np.where(sp['mask'])
    spr_layer[ys,xs+ox]=T[ys,xs]; spr_a[ys,xs+ox]=1
    place[sp['name']]=dict(src_cx=round(float(sp['cx']),1),shift_x=int(ox-DX),scale_at_row=round(float(s),3))
# ---------- head layer at DX
head=np.zeros((Hc,Wc,3),np.float32); head_a=np.zeros((Hc,Wc),bool); headr_a=np.zeros((Hc,Wc),bool)
ys,xs=np.where(Hi); head[ys,xs+DX]=T[ys,xs]; head_a[ys,xs+DX]=True
ys,xs=np.where(Hr); headr=np.zeros((Hc,Wc,3),np.float32); headr[ys,xs+DX]=T[ys,xs]; headr_a[ys,xs+DX]=True
# ---------- union mask and ring (2x supersampled)
M=np.maximum(np.maximum(alpha,spr_a),head_a.astype(np.float32))
M2=cv2.resize(M,(Wc*2,Hc*2),interpolation=cv2.INTER_LINEAR)>0.5
dout=ndi.distance_transform_edt(~M2)/2.0
ring2=((dout>0)&(dout<=RING)).astype(np.float32)
ring_a=cv2.resize(ring2,(Wc,Hc),interpolation=cv2.INTER_AREA)
# ---------- background like T0's (near-black with fine grain)
rng=np.random.default_rng(5)
n=ndi.gaussian_filter(rng.standard_normal((Hc,Wc)),0.9)
n=n/n.std()*1.2
bgc=np.clip(np.round(12.7+n),0,255)
out=np.repeat(bgc[:,:,None],3,2).astype(np.float32)
out=out*(1-ring_a[...,None])+170.0*ring_a[...,None]
out=out*(1-alpha[...,None])+body*alpha[...,None]
out[spr_a>0]=spr_layer[spr_a>0]
hr=headr_a&(alpha<0.02)&(spr_a==0)
out[hr]=headr[hr]
out[head_a]=head[head_a]
out8=np.clip(np.round(out),0,255).astype(np.uint8)
Image.fromarray(out8).save(B+'tall5/work/cand_C_raw.png')
np.save(B+'tall5/work/headmask.npy',head_a)
json.dump(dict(k=k,DX=DX,canvas=[Wc,Hc],sole_new=y_sole_new,head=HEAD,skull=SKULL,chin=CHIN,YB=YB,CX=CX,Y0=Y0,sprites=place,
               fig_left=float(left_new+DX-RING),fig_right=float(right_new+DX+RING),fig_bottom=float(bottom_new+RING)),
          open(B+'tall5/work/build_params.json','w'),indent=1)
