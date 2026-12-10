import sys; sys.path.insert(0,'tools')
from lib14 import *
from t_halo import outside
def specks(I,maxarea=6,dev=6):
    o,d,L=outside(I); S=sat(I)
    nb=(np.abs(I-np.array([201,201,202])).max(-1)>dev)        # not background
    n,lab,st,cen=cv2.connectedComponentsWithStats(nb.astype(np.uint8),connectivity=8)
    out=[]
    for i in range(1,n):
        if st[i,4]<=maxarea:
            x,y,w,h=st[i,:4]
            m=lab[y:y+h,x:x+w]==i
            if not o[y:y+h,x:x+w][m].all(): continue
            out.append((int(cen[i,0]),int(cen[i,1]),int(st[i,4]),int(L[y:y+h,x:x+w][m].min())))
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        sp=specks(load(n)); print(n,len(sp)); print(sp[:200])
