import sys, json, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
def load_L(p):
    a=np.array(Image.open(p).convert('RGB')).astype(float)
    return a, 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def darkness(L,size=9):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(size,size))
    return cv2.morphologyEx(L.astype(np.float32),cv2.MORPH_CLOSE,k)-L
def resample(P,step=1.0):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    t=np.arange(0,d[-1]+1e-9,step)
    return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
def trace(D,P,half=4.0,thr=10.0,step=1.0):
    Q=resample(P,step); out=[]
    T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    N=np.c_[-T[:,1],T[:,0]]
    ts=np.arange(-half,half+1e-9,0.1)
    for q,n in zip(Q,N):
        xs=q[0]+ts*n[0]; ys=q[1]+ts*n[1]
        v=ndi.map_coordinates(D,[ys,xs],order=1)
        k=int(np.argmax(v))
        if v[k]<thr: out.append((q[0],q[1],float(v[k]),0)); continue
        # centroid of values above half max
        m=v>=v[k]*0.6
        # restrict to connected segment around k
        lab,_=ndi.label(m); m=lab==lab[k]
        tc=(ts[m]*v[m]).sum()/v[m].sum()
        out.append((q[0]+tc*n[0],q[1]+tc*n[1],float(v[k]),1))
    return np.array(out)
if __name__=='__main__':
    img=sys.argv[1]; P=json.loads(sys.argv[2]); half=float(sys.argv[3]) if len(sys.argv)>3 else 4
    a,L=load_L(img); D=darkness(L,9)
    r=trace(D,P,half)
    for row in r[::3]: print('%.2f %.2f D=%.0f %d'%tuple(row))
