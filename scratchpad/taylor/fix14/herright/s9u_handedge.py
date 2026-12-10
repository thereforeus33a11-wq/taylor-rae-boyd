# s9u: L89, bare hand's back edge (rows ~1156-1192): the first two skin pixels inside the outline still carry the
# old rim sliver: a too-light 1 px stripe (L~208 against ~185 on the rest of this edge) and a greyish column next
# to it (saturation 42-62 against ~72). Both are set to the edge profile measured on the clean rows of the same
# edge just above and below (k = 1, 2 pixels past the line's anti-aliasing). Ink and AA pixels are not touched.
# The hand is covered by the glove in the clothed image, so this is bare-only.
import sys; sys.path.insert(0,'tools')
from lib14 import *
B=load('w/s9t_B.png'); L=lum(B); S=sat(B)
def edge(y):
    r=L[y,712:740]; e=712+np.where(r<120)[0].max()
    k1=e+1
    if L[y,k1]<150: k1+=1          # the line's own AA pixel is kept
    return e,k1
ref={1:[],2:[],3:[]}
for y in list(range(1141,1150))+list(range(1197,1207)):
    e,k1=edge(y)
    for k in (1,2,3): ref[k].append(B[y,k1+k-1])
ref={k:np.median(np.array(v),0) for k,v in ref.items()}
print('ref', {k:(v.astype(int),int(lum(v[None])[0])) for k,v in ref.items()})
O=B.copy(); n=0
for y in range(1154,1194):
    e,k1=edge(y)
    for k in (1,2,3):
        x=k1+k-1
        if k<3 and (L[y,x]>lum(ref[k][None])[0]+8 or S[y,x]<64):
            # follow the row's own edge-shadow tone (k=3 pixel) within +-5 %
            f=np.clip(L[y,k1+2]/lum(ref[3][None])[0],0.95,1.05)
            O[y,x]=ref[k]*f; n+=1
print('pixels set',n)
save(O,'w/s9u_B.png'); save(load('w/s9t_C.png'),'w/s9u_C.png')
