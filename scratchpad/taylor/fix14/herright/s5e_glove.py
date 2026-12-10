# s5e: hand back edge. Clothed: the glove's ragged outer edge (grey-brown specks, 709-727, 1120-1226) is
# replaced by the bare hand's crisp outline and the skin outside it (the glove edge sat only 1-2 px further out).
# Bare: the lavender/grey sliver inside the hand's back outline (721-729, 1140-1195) becomes hand skin.
import sys; sys.path.insert(0,'tools')
from lib14 import *
C=load('w/s5d_C.png'); B=load('w/s5d_B.png'); Lb=lum(B)
for y in range(1120,1228):
    x2=700
    while Lb[y,x2]>=70 and x2<760: x2+=1
    xb=x2
    while Lb[y,x2]<70 and x2<770: x2+=1
    xe=x2            # first px inside the bare outline
    w=min(1.0,(y-1119)/4.0,(1227-y)/4.0)
    seg=slice(xb-6,xe)
    C[y,seg]=(w*B[y,seg]+(1-w)*C[y,seg])
    # bare: low-saturation light px just inside the outline -> skin from further in
    S=B[y].max(1)-B[y].min(1)
    sk=np.median(B[y,xe+5:xe+9],axis=0)
    for x in range(xe,xe+5):
        if S[x]<42 and Lb[y,x]>120:
            B[y,x]=sk
        elif S[x]<42 and Lb[y,x]>45:
            ls=float(lum(sk[None,None].astype(np.uint8))[0,0]); a=np.clip((ls-Lb[y,x])/max(ls-20,1),0,1)
            B[y,x]=a*INK+(1-a)*sk
save(C,'w/s5e_C.png'); save(B,'w/s5e_B.png')
