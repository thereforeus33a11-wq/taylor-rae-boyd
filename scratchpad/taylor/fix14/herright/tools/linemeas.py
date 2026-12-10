from lib14 import *
def runcov(prof,lbg=201.0,ink=14.0):
    """coverage of a dark line along a 1-D luminance profile (outer side first): the run around the darkest
    pixel; outer AA mixes with the background, inner AA with the rim (the lighter plateau just past the run)."""
    prof=np.asarray(prof,float); i0=int(np.argmin(prof)); n=len(prof)
    a=i0
    while a>0 and prof[a-1]<lbg-2: a-=1
    b=i0
    while b<n-2 and (prof[b+1]<90 or prof[b+1]<min(199,prof[b+1:b+4].max()-4)): b+=1
    rr=prof[b+1:b+4].max() if b<n-1 else lbg
    xs=np.arange(a,b+1)
    cov=np.array([np.clip(((lbg if x<i0 else rr)-prof[x])/((lbg if x<i0 else rr)-ink),0,1) for x in xs])
    return xs,cov,rr
def centre_width(prof,x0):
    xs,cov,rr=runcov(prof); W=cov.sum(); return x0+(xs*cov).sum()/max(W,1e-3),W
