# s7d: areola in profile (DECISIONS E): a soft pinkish-brown cap at the breast apex, hugging the contour,
# about the front view's areola diameter (~24 px) along the contour, ~5 px deep at the nipple, soft inner edge;
# the small nipple bump a little darker. Tone change only (the skin's shading is kept by a multiplicative tint).
import sys; sys.path.insert(0,'tools')
from lib14 import *
B=load('w/s7c_B.png'); C=load('w/s7c_C.png')
L=lum(B); S=sat(B)
x0,y0,x1,y1=940,530,1015,615
sub=B[y0:y1,x0:x1]; Ls=L[y0:y1,x0:x1]
ink=(Ls<120).astype(np.uint8)
# skin = non-ink, non-background, connected to a seed inside the breast
bgm=bgmask(B)[y0:y1,x0:x1]
cand=((Ls>=120)&~bgm).astype(np.uint8)
n,lab=cv2.connectedComponents(cand,connectivity=4)
skin=lab==lab[575-y0,975-x0]
dist=cv2.distanceTransform((1-ink).astype(np.uint8),cv2.DIST_L2,5)   # distance to the outline
gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
N=np.array([991.0,570.0])                                         # nipple base centre
r=np.sqrt((gx-N[0])**2+((gy-N[1])*1.0)**2)
Rc=16.5; Tmax=6.5
T=Tmax*np.sqrt(np.clip(1-(r/Rc)**2,0,1))
a=np.clip((T-dist)/1.6+0.5,0,1)*(T>0.3)
a=cv2.GaussianBlur(a.astype(np.float32),(0,0),0.7)*skin
base=np.array([236,202,175],np.float32); AREO=np.array([218,148,124],np.float32); NIP=np.array([200,124,102],np.float32)
ratio=AREO/base; ratio2=NIP/base
# nipple bump: skin pixels beyond the breast's base contour (line through the contour above and below the bump)
# base contour approximated by the chord from (982,558) to (998,583)
p,q=np.array([982.0,558.0]),np.array([998.5,583.0]); dv=(q-p)/np.linalg.norm(q-p); nv=np.array([dv[1],-dv[0]])
sd=(gx-p[0])*nv[0]+(gy-p[1])*nv[1]
nip=np.clip(sd/1.5+0.3,0,1)*(r<10)*skin
rimk=np.clip((S[y0:y1,x0:x1]-30)/20,0,1)          # leave the blue-grey rim band untinted
a=a*rimk; nip=nip*rimk
k=(1-a[...,None])+a[...,None]*ratio
k=k*((1-nip[...,None])+nip[...,None]*(ratio2/ratio))
B2=B.copy(); B2[y0:y1,x0:x1]=sub*k
print('cap px',(a>0.05).sum(),'nipple px',(nip>0.05).sum(), 'sd sign check', sd[570-y0,996-x0], sd[575-y0,975-x0])
save(B2,'w/s7d_B.png'); save(C,'w/s7d_C.png')
