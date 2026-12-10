import numpy as np
def row_runs(g, y, x0, x1, thr=100):
    d=g[y,x0:x1]<thr; out=[]; i=0
    while i<len(d):
        if d[i]:
            j=i
            while j<len(d) and d[j]: j+=1
            out.append((x0+i, x0+j-1)); i=j
        else: i+=1
    return out
def trace(img, ctrl, tol=7, thr=100):
    """ctrl: list of (y,x) guesses. returns dict y->(center, left, right) of the dark run nearest the guess."""
    g=img.mean(2)
    ys=np.array([c[0] for c in ctrl],float); xs=np.array([c[1] for c in ctrl],float)
    out={}
    prev=None
    for y in range(int(ys.min()), int(ys.max())+1):
        gx=np.interp(y,ys,xs)
        if prev is not None: gx=0.5*gx+0.5*prev
        rs=row_runs(g,y,int(gx-tol-6),int(gx+tol+7),thr)
        best=None
        for a,b in rs:
            c=(a+b)/2
            if abs(c-gx)<=tol and (best is None or abs(c-gx)<abs(best[0]-gx)): best=(c,a,b)
        if best is not None:
            out[y]=best; prev=best[0]
    return out
