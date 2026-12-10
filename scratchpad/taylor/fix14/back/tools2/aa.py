# anti-aliased coverage helpers
import numpy as np
W,H=1664,2496
def cov_below_curve(fx, x0, x1, y0, y1, ss=8):
    """coverage of {y > f(x)} in pixel grid [x0,x1)x[y0,y1) ; pixel (x,y) spans [x,x+1)x[y,y+1); f(x) gives the
    boundary in the same continuous coordinates. fx: callable on float arrays."""
    xs=np.arange(x0,x1)[:,None]+ (np.arange(ss)+0.5)[None,:]/ss   # (nx, ss)
    fv=fx(xs.ravel()).reshape(xs.shape)                              # boundary per subsample column
    ys=np.arange(y0,y1)[:,None]+(np.arange(ss)+0.5)[None,:]/ss      # (ny, ss)
    # fraction of subsamples (sx,sy) with y>f(x)
    cov=np.zeros((y1-y0,x1-x0),np.float32)
    for k in range(ss):
        f=fv[:,k][None,:]          # (1,nx)
        for j in range(ss):
            cov+=(ys[:,j][:,None]>f)
    return cov/(ss*ss)
def interp_fn(xs, ys, ext='linear'):
    xs=np.asarray(xs,float); ys=np.asarray(ys,float)
    def f(x):
        x=np.asarray(x,float); v=np.interp(x,xs,ys)
        if ext=='linear':
            s0=(ys[1]-ys[0])/(xs[1]-xs[0]); s1=(ys[-1]-ys[-2])/(xs[-1]-xs[-2])
            v=np.where(x<xs[0],ys[0]+(x-xs[0])*s0,v); v=np.where(x>xs[-1],ys[-1]+(x-xs[-1])*s1,v)
        return v
    return f
