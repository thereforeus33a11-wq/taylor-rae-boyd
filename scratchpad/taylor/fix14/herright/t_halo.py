import sys; sys.path.insert(0,'tools')
from lib14 import *
def outside(I,kthr=110,cthr=140,ck=9):
    # outside = border-connected region of the background, the outline closed (ink L<140, 9 px closing) so that
    # small gaps in a line (navel piercing, thin tapers) cannot leak the flood into the figure
    L=lum(I); K=(L<kthr).astype(np.uint8)
    Kc=cv2.morphologyEx((L<cthr).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ck,ck)))
    n,lab=cv2.connectedComponents(1-Kc,connectivity=4)
    border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    o=np.isin(lab,[b for b in border if b!=0])
    d=cv2.distanceTransform(1-K,cv2.DIST_L2,5)
    return o,d,L
def stats(I,name,bgL=201):
    o,d,L=outside(I); S=sat(I); m0=o&(S<14)
    print(name, 'outside px',o.sum())
    for a,b in [(0.9,1.1),(1.3,1.5),(1.9,2.1),(2.1,2.4),(2.7,3.1),(3.1,3.7),(3.9,4.5),(5,7)]:
        m=m0&(d>a)&(d<b)
        print('  d %.1f-%.1f n %6d meanL %.1f  frac<%d %.3f frac<%d %.3f'%(a,b,m.sum(),L[m].mean(),bgL-11,(L[m]<bgL-11).mean(),bgL-21,(L[m]<bgL-21).mean()))
if __name__=='__main__':
    for nm,p in [('v13C','../../fix13/herright/clothed_v13.png'),('v13B','../../fix13/herright/bare_v13.png'),('curC','w/s9d_C.png'),('curB','w/s9d_B.png'),('v12ref','w/ref_L12c.png')]:
        stats(load(p),nm)
