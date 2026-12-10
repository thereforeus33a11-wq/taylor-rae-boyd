import sys; sys.path.insert(0,'tools')
from lib14 import *
BG=np.array([201,201,202],np.float32)
def detached(I,thr=178,maxa=8):
    L=lum(I)
    flat=(np.abs(I-BG).max(-1)<=3).astype(np.uint8)
    D=(L<thr).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(D,connectivity=8)
    big=np.isin(lab,[i for i in range(1,n) if st[i,4]>maxa])
    dbig=cv2.distanceTransform((~big).astype(np.uint8),cv2.DIST_L2,5)
    nearflat=cv2.dilate(flat,np.ones((5,5),np.uint8)).astype(bool)
    out=[]
    for i in range(1,n):
        if st[i,4]>maxa: continue
        m=lab==i; x,y,w,h=st[i,:4]
        dd=dbig[y:y+h,x:x+w][m[y:y+h,x:x+w]].min()
        if dd<=4.5 and nearflat[y:y+h,x:x+w][m[y:y+h,x:x+w]].any():
            out.append((int(cen[i,0]),int(cen[i,1]),int(st[i,4]),round(float(dd),1),int(L[y:y+h,x:x+w][m[y:y+h,x:x+w]].min())))
    return out
if __name__=='__main__':
    for nm in sys.argv[1:]:
        r=detached(load(nm)); print(nm,len(r)); print(r)
