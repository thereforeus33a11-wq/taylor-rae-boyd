import sys, numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
img, stp, logp = sys.argv[1:4]
def load(p,m):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:, ::-1].copy() if m else a
N=load(img,True); B=load('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/final/clothed_hisright.png',True)
L=lambda a:a@np.array([.299,.587,.114])
st=np.load(stp); sy=st['seam_y']; lg=json.load(open(logp)); xa,xb=lg['seam']['x_range']
def prep(Lm): return ndi.median_filter(Lm,5) if len(sys.argv)>4 else ndi.uniform_filter1d(ndi.median_filter(Lm,5),5,axis=1)
def step(Lp,x,s0,k=6,g=3):
    ys=np.r_[np.arange(s0-g-k,s0-g+1),np.arange(s0+g,s0+g+k+1)]
    v=Lp[ys,x]; side=(ys>s0).astype(float)
    M=np.c_[np.ones_like(ys),ys-s0,side]
    return np.linalg.lstsq(M,v,rcond=None)[0][2]
LN,LB=prep(L(N)),prep(L(B))
cols=range(xa+8,xb-7)
s=[step(LN,x,int(round(sy[x]))) for x in cols]
f=[step(LB,x,int(round(sy[x]))-25) for x in cols]
print('seam rows',int(min(sy[xa:xb+1])),int(max(sy[xa:xb+1])),'step mean|.|',np.mean(np.abs(s)).round(2),'signed',np.mean(s).round(2),'| noise floor (orig, 25 rows above)',np.mean(np.abs(f)).round(2))
