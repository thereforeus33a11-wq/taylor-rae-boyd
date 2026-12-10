"""Body from the raw qwen edit (closest to the original silhouette); flat chest fabric and belt from the seedream passes."""
import sys, numpy as np, cv2
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from fig import *
q=np.load('q_w.npy'); s=np.load('s_w.npy')
yy,xx=np.mgrid[0:H,0:W]
poly=np.array([(640,585),(1030,585),(1045,700),(1040,800),(1000,830),(990,885),(675,885),(660,830),(625,800),(622,700)],np.int32)
R=np.zeros((H,W),np.uint8); cv2.fillPoly(R,[poly],1)
R=cv2.GaussianBlur(R.astype(np.float32),(0,0),7)
out=q*(1-R[...,None])+s*R[...,None]
# belt: per-row horizontal resample of the seedream belt rows into the qwen hip width
fq=figure_mask(q); fs=figure_mask(s)
def crun(m,y):
    for a,b in runs(m[y]):
        if a<=832<b: return a,b
y0,y1=1043,1128
for y in range(y0,y1):
    rq=crun(fq,y); rs=crun(fs,y)
    if not rq or not rs: continue
    inset=9
    qa,qb=rq[0]+inset,rq[1]-inset; sa,sb=rs[0]+inset,rs[1]-inset
    xs=np.arange(qa,qb); src=sa+(xs-qa)*(sb-sa)/max(qb-qa,1)
    row=np.stack([np.interp(src,np.arange(W),s[y,:,c]) for c in range(3)],1)
    wv=min(1,(y-y0+1)/4,(y1-1-y)/8)
    wh=np.clip(np.minimum(xs-qa,qb-1-xs)/6,0,1)
    w=(wv*wh)[:,None]
    out[y,qa:qb]=out[y,qa:qb]*(1-w)+row*w
Image.fromarray(np.clip(out,0,255).round().astype(np.uint8)).save(sys.argv[1])
