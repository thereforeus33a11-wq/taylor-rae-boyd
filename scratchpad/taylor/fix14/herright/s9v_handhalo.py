# s9v: (found while checking L86-L91) a 1-3 px pale sliver runs along the buttock side of the hand / glove back
# outline on the tanned skin (rows 1146-1221, both images): untanned-coloured pixels (G/R 0.74-0.85, L 185-209)
# between the tan skin (L~170, G/R~0.69) and the line - a light halo, not skin. Each halo pixel becomes the row's
# tan skin colour; the line's anti-aliasing pixel keeps its ink coverage (estimated against the halo colour it was
# blended with) and is re-blended against the tan, so the line never gets lighter or thinner.
import sys; sys.path.insert(0,'tools')
from lib14 import *
def fix(I):
    O=I.copy(); L=lum(I); GR=I[...,1]/np.maximum(I[...,0],1); n=0
    for y in range(1144,1224):
        r=L[y,700:740]; xs=np.where(r<60)[0]
        if not len(xs): continue
        s=700+xs.min()
        tx=[x for x in range(s-9,s-2) if GR[y,x]<0.735 and abs(L[y,x]-170)<25]
        if len(tx)<2: continue
        T=np.median(I[y,tx],0); LT=lum(T[None])[0]
        H=None
        for x in range(s-4,s-1):
            if GR[y,x]>0.735 or L[y,x]>LT+10:
                if H is None or L[y,x]>lum(H[None])[0]: H=I[y,x].copy()
                O[y,x]=T; n+=1
        x=s-1
        if GR[y,x]>0.735 or L[y,x]>LT+10 or H is not None:
            Hc=H if H is not None else I[y,x]
            HL=max(lum(Hc[None])[0],L[y,x])
            c=np.clip((HL-L[y,x])/max(HL-14,1),0,1)
            O[y,x]=c*np.array(INK,np.float32)+(1-c)*T; n+=1
    return O,n
C=load('w/s9u_C.png'); B=load('w/s9u_B.png')
C2,nc=fix(C); B2,nb=fix(B); print('changed',nc,nb)
save(C2,'w/s9v_C.png'); save(B2,'w/s9v_B.png')
