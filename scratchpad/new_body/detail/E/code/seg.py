import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
H=np.asarray(Image.open('t5_head4x.png').convert('RGB')).astype(np.float32)
R,G,B=H[...,0],H[...,1],H[...,2]
L=0.3*R+0.59*G+0.11*B; r=R-np.maximum(G,B); sat=H.max(2)-H.min(2)
def X(x): return (x-704)*4+1.5
def Y(y): return (y-56)*4+1.5
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
scl=ss(95,140,L)*(1-ss(18,30,sat))
iri=ss(22,34,r)*(1-ss(150,175,L))
interior=np.maximum(scl,iri)
np.save('work_interior.npy',interior)
def comp(x0,y0,x1,y1,seed,hair=None):
    sl=(slice(int(Y(y0)),int(Y(y1))),slice(int(X(x0)),int(X(x1))))
    m=interior[sl]>0.5
    if hair is not None: m&=~hair[sl]
    lab,_=ndi.label(m); s=lab[int(Y(seed[1]))-sl[0].start,int(X(seed[0]))-sl[1].start]
    O=np.zeros(interior.shape,bool); O[sl]=ndi.binary_fill_holes(lab==s)
    return O
yy,xx=np.mgrid[0:H.shape[0],0:H.shape[1]]
# hair for right eye: lock left of line x=889-0.225*(y-300) (T5 coords), strand x 902-915 above y 338
ty=(yy-1.5)/4+56; tx=(xx-1.5)/4+704
hairR=(tx<889-0.225*(ty-300)+0.5)|((tx>901)&(tx<916)&(ty<338))
np.save('work_hairR.npy',hairR)
OL=comp(962,318,1064,364,(1003,342))
OR=comp(864,326,936,366,(890,350),hairR)
np.save('work_OL.npy',OL); np.save('work_OR.npy',OR)
for n,O in [('L',OL),('R',OR)]:
    ys,xs=np.nonzero(O); print(n,'area4x',O.sum(),'x',(xs.min()-1.5)/4+704,(xs.max()-1.5)/4+704,'y',(ys.min()-1.5)/4+56,(ys.max()-1.5)/4+56)
vis=H.copy(); vis[OL]=vis[OL]*0.5+np.array([0,255,0])*0.5; vis[OR]=vis[OR]*0.5+np.array([0,255,255])*0.5
vis[hairR]=vis[hairR]*0.6+np.array([255,0,255])*0.4
cv2.imwrite('seg_vis.jpg',cv2.cvtColor(vis[int(Y(296)):int(Y(372)),int(X(856)):int(X(1068))].astype(np.uint8),cv2.COLOR_RGB2BGR))
