# s9e: outer halo fringe. The v12 lines restored in s1 carried v12's white halo and its sharpening ring; unmixing
# the halo to the background left a 1 px light-grey, stair-stepped fringe one pixel OUTSIDE the line's own AA edge
# (hair silhouette, ahoge, back of the legs, feet). Per DECISIONS A the fringe is repainted with the background
# grey: only light neutral pixels outside the black line, at least ~2 px from its ink core, and only BESIDE a line
# (the ink runs on past the pixel in both directions along the line), so line tips and thin strands keep their
# taper. Ink and the line's own AA pixels are not touched.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from t_halo import outside
BG=np.array([201,201,202],np.float32)
def fringe(I,excl):
    o,d,L=outside(I); S=sat(I)
    K=(L<100)
    cand=o&(S<14)&(L>=150)&(L<199)&(d>=1.9)&(d<=3.6)&~excl
    ys,xs=np.nonzero(cand); F=np.zeros_like(cand)
    for y,x in zip(ys,xs):
        win=K[y-4:y+5,x-4:x+5]; ky,kx=np.nonzero(win); ky=ky-4; kx=kx-4
        r=np.hypot(ky,kx); m=r<=4.3
        if m.sum()<3: continue
        ky,kx,r=ky[m],kx[m],r[m]
        j=np.argmin(r); n=np.array([ky[j],kx[j]],float); n/=np.linalg.norm(n)
        t=np.array([-n[1],n[0]])
        pr=ky*t[0]+kx*t[1]
        if pr.min()<=-1.5 and pr.max()>=1.5: F[y,x]=True
    return F
excl=np.zeros((H,W),bool)
excl[250:480,900:1020]=True          # face profile (out of scope): untouched
if __name__=='__main__':
    C=load('w/s9d_C.png'); B=load('w/s9d_B.png')
    Fc=fringe(C,excl); Fb=fringe(B,excl)
    C2=C.copy(); C2[Fc]=BG; B2=B.copy(); B2[Fb]=BG
    print('fringe px C',Fc.sum(),'B',Fb.sum())
    save(C2,'w/s9e_C.png'); save(B2,'w/s9e_B.png')
    np.save('w/s9e_F.npy',np.stack([Fc,Fb]))
