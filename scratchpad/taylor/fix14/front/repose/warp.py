import numpy as np, cv2, json
def tps_fit(T, S, lam=1e-3):
    T=np.asarray(T,float); S=np.asarray(S,float); n=len(T)
    d=np.sqrt(((T[:,None,:]-T[None,:,:])**2).sum(-1)); K=np.where(d>0, d**2*np.log(d+1e-12), 0)
    P=np.hstack([np.ones((n,1)),T])
    A=np.zeros((n+3,n+3)); A[:n,:n]=K+lam*np.eye(n); A[:n,n:]=P; A[n:,:n]=P.T
    b=np.zeros((n+3,2)); b[:n]=S
    w=np.linalg.solve(A,b)
    return T,w
def tps_eval(model, X):
    T,w=model; n=len(T)
    out=np.zeros((len(X),2))
    out+=w[n]+X@w[n+1:]
    for i0 in range(0,len(X),20000):
        x=X[i0:i0+20000]
        d=np.sqrt(((x[:,None,:]-T[None,:,:])**2).sum(-1)); K=np.where(d>0, d**2*np.log(d+1e-12), 0)
        out[i0:i0+20000]+=K@w[:n]
    return out
def remap_region(img, model, box, interp=cv2.INTER_CUBIC):
    x0,y0,x1,y1=box
    yy,xx=np.mgrid[y0:y1,x0:x1]
    X=np.stack([xx.ravel()+0.0, yy.ravel()+0.0],1)
    S=tps_eval(model,X)
    mx=S[:,0].reshape(yy.shape).astype(np.float32); my=S[:,1].reshape(yy.shape).astype(np.float32)
    return mx,my
