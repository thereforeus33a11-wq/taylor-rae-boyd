import sys; sys.path.insert(0,'tools')
from lib14 import *
from s9g_bumps import beside
BG=np.array([201,201,202],np.float32)
def tipcands(I,excl):
    L=lum(I); S=sat(I)
    flat=(np.abs(I-BG).max(-1)<=3).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(flat,connectivity=4)
    P=np.isin(lab,[i for i in range(1,n) if st[i,4]>=40])
    zone=cv2.dilate(P.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(bool)
    m,lab2=cv2.connectedComponents((L>=140).astype(np.uint8),connectivity=4)
    zone&=np.isin(lab2,np.unique(lab2[P]))&~excl
    K=(L<110).astype(np.uint8); d=cv2.distanceTransform(1-K,cv2.DIST_L2,5)
    cand=zone&(S<25)&(L>=120)&(L<199)&(d>=0.9)&(d<=4.5)
    Kb=L<140; T=np.zeros_like(cand)
    for y,x in zip(*np.nonzero(cand)):
        if not beside(Kb,y,x): T[y,x]=True
    return T
if __name__=='__main__':
    from s9i_gapfringe import EXCL
    for nm in 'CB':
        I=load('w/s9i_%s.png'%nm); T=tipcands(I,EXCL)
        n,lab,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(T.astype(np.uint8),np.ones((5,5),np.uint8)),connectivity=8)
        cl=[(int(cen[i,0]),int(cen[i,1]),int((T&(lab==i)).sum())) for i in range(1,n)]
        print(nm,len(cl),cl)
        np.save('w/tips_%s.npy'%nm,T)
