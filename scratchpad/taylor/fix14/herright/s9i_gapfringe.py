# s9i: the same restored-line fringe (s9e) inside enclosed background gaps (between hair strands, between arm and
# body), which s9e's outside-flood did not reach: grey dots 2-3 px off the line edge, forming dotted streaks.
# Gaps = flat background pockets (|colour - bg| <= 3, >= 40 px), only on their side of the line (non-ink path). Within 4 px of a pocket, light neutral pixels
# >= ~2 px from the ink core and beside a line (not at a tip) are repainted with the background grey.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from s9g_bumps import beside
BG=np.array([201,201,202],np.float32)
EXCL=np.zeros((H,W),bool); EXCL[250:480,900:1020]=True      # face profile (out of scope): untouched
EXCL[860:915,985:1015]=True                                   # navel piercing bar (thin grey line in the background)
EXCL[1030:1180,940:1015]=True                                 # tuft wisps at the mons / belly contour
def gapfringe(I):
    L=lum(I); S=sat(I)
    flat=(np.abs(I-BG).max(-1)<=3).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(flat,connectivity=4)
    keep=[i for i in range(1,n) if st[i,4]>=40]
    P=np.isin(lab,keep)
    zone=cv2.dilate(P.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(bool)
    # same side of the line as the background: connected to a pocket through non-ink (L>=140) pixels
    m,lab2=cv2.connectedComponents((L>=140).astype(np.uint8),connectivity=4)
    side=np.isin(lab2,np.unique(lab2[P]))
    zone&=side&~EXCL
    K=(L<110).astype(np.uint8); d=cv2.distanceTransform(1-K,cv2.DIST_L2,5)
    cand=zone&(S<20)&(L>=150)&(L<199)&(d>=1.9)&(d<=3.6)
    Kb=L<140; F=np.zeros_like(cand)
    for y,x in zip(*np.nonzero(cand)):
        if beside(Kb,y,x): F[y,x]=True
    return F,P
if __name__=='__main__':
    C=load('w/s9h_C.png'); B=load('w/s9h_B.png')
    Fc,Pc=gapfringe(C); Fb,Pb=gapfringe(B)
    print('pockets px C',Pc.sum(),'B',Pb.sum(),'| fringe px C',Fc.sum(),'B',Fb.sum())
    C2=C.copy(); C2[Fc]=BG; B2=B.copy(); B2[Fb]=BG
    save(C2,'w/s9i_C.png'); save(B2,'w/s9i_B.png'); np.save('w/s9i_F.npy',np.stack([Fc,Fb]))
    bs=64
    for nm,F in [('C',Fc),('B',Fb)]:
        ys,xs=np.nonzero(F); print(nm,sorted(set(zip((xs//bs*bs).tolist(),(ys//bs*bs).tolist()))))
