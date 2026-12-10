import sys,numpy as np; from PIL import Image
def Lm(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return 0.3*a[...,0]+0.59*a[...,1]+0.11*a[...,2]
def halo(L,xr,ytop,ybot):
    res=[]
    for x in xr:
        col=L[ytop:ybot,x]; d=np.nonzero(col<70)[0]
        if not len(d): continue
        t=ytop+d[0]
        ring=L[t-3:t,x]; far=L[t-8:t-5,x]
        res.append((ring.max()-far.mean(), ring.mean()-far.mean()))
    r=np.array(res); return dict(n=len(r),pale_cols=int((r[:,0]>4).sum()),mean_ringmax_minus_skin=round(float(r[:,0].mean()),1))
for p in sys.argv[1:]:
    L=Lm(p); print(p,'L',halo(L,range(990,1046),316,340),'R',halo(L,range(890,925),326,345))
