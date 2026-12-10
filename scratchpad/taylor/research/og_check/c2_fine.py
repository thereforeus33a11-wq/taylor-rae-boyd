import numpy as np, cv2, glob, json
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(f): return np.asarray(Image.open(glob.glob(D+f+'*')[0]).convert('RGB'))
p1=load('9a2d88df'); p3=load('f0e82b9e'); p2=cv2.resize(load('33a7fbe2'),(2459,4322),interpolation=cv2.INTER_CUBIC)
pages={'p1':p1,'p2':p2,'p3':p3}
K=2.0
pg={k:cv2.cvtColor(cv2.resize(v,None,fx=1/K,fy=1/K,interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY) for k,v in pages.items()}
jobs={'12798f63':('p2',None),'e588cf40':('p3',None),'7570699c':('p2',None),'682ff3a1':('p2',None),'6df88b20':('p2',None),
 'e0ecdde0':('p1',None),'eb06e4b5':('p3',(0.05,0.05,0.95,0.85)),'dbcb6747':('p1',(0.03,0.05,0.62,0.95)),'3401617f':('p1',(0.03,0.05,0.45,0.95)),
 'dbcb6747full':('p1',None),'3401617ffull':('p1',None),'eb06e4b5full':('p3',None)}
out={}
for f,(k,box) in jobs.items():
    c=load(f[:8]); g=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY); h,w=g.shape
    if box is None: box=(0.04,0.04,0.96,0.96)
    x0,y0,x1,y1=int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)
    g=g[y0:y1,x0:x1]
    best=(-1,)
    for s in np.arange(1.45,1.68,0.004):
        t=cv2.resize(g,None,fx=s/K,fy=s/K,interpolation=cv2.INTER_AREA)
        p=pg[k]
        if t.shape[0]>=p.shape[0] or t.shape[1]>=p.shape[1]: continue
        r=cv2.matchTemplate(p,t,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
        if mv>best[0]: best=(mv,s,ml[0]*K-s*x0,ml[1]*K-s*y0)
    mv,s,ox,oy=best
    out[f]=dict(page=k,score=round(float(mv),3),scale=round(float(s),3),offset=(round(float(ox)),round(float(oy))))
    print(f,out[f],flush=True)
json.dump(out,open('c2_fine.json','w'),indent=1)
