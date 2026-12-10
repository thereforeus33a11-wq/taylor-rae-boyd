# s9g: single light pixels stuck to the outside of a line (1-px bumps left from the old halo, coloured by the hair
# so s9e's neutral test skipped them) and the few isolated background specks. Only pixels outside the outline,
# beside a line (not at a tip), >= ~2 px from its ink core, with at most one non-background 4-neighbour, are
# repainted with the background grey; isolated specks of <= 2 px likewise.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from t_halo import outside
from t_specks import specks
BG=np.array([201,201,202],np.float32)
def beside(K,y,x):
    win=K[y-5:y+6,x-5:x+6]; ky,kx=np.nonzero(win); ky=ky-5; kx=kx-5
    r=np.hypot(ky,kx); m=r<=5.0
    if m.sum()<3: return False
    ky,kx,r=ky[m],kx[m],r[m]; j=np.argmin(r); n=np.array([ky[j],kx[j]],float); n/=np.linalg.norm(n)
    t=np.array([-n[1],n[0]]); pr=ky*t[0]+kx*t[1]
    return pr.min()<=-1.5 and pr.max()>=1.5
def bumps(I,excl):
    o,d,L=outside(I); S=sat(I); K=L<140
    nb=(np.abs(I-BG).max(-1)>6)
    n4=np.zeros(nb.shape,int)
    n4[1:]+=nb[:-1]; n4[:-1]+=nb[1:]; n4[:,1:]+=nb[:,:-1]; n4[:,:-1]+=nb[:,1:]
    cand=o&nb&(S<40)&(L>=150)&(L<199)&(d>=1.9)&(d<=4.2)&(n4<=1)&~excl
    F=np.zeros_like(cand)
    for y,x in zip(*np.nonzero(cand)):
        if beside(K,y,x): F[y,x]=True
    for (x,y,a,lm) in specks(I,maxarea=2):
        if not excl[y,x]: F[y-1:y+2,x-1:x+2]|=(np.abs(I[y-1:y+2,x-1:x+2]-BG).max(-1)>6)
    return F
excl=np.zeros((H,W),bool); excl[250:480,900:1020]=True
if __name__=='__main__':
    C=load('w/s9f_C.png'); B=load('w/s9f_B.png')
    Fc=bumps(C,excl); Fb=bumps(B,excl)
    print('bump px C',Fc.sum(),'B',Fb.sum())
    C2=C.copy(); C2[Fc]=BG; B2=B.copy(); B2[Fb]=BG
    save(C2,'w/s9g_C.png'); save(B2,'w/s9g_B.png'); np.save('w/s9g_F.npy',np.stack([Fc,Fb]))
    for nm,F in [('C',Fc),('B',Fb)]:
        ys,xs=np.nonzero(F); print(nm,list(zip(xs.tolist(),ys.tolist()))[:80])
