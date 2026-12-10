import numpy as np, cv2, glob, json
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(f): return np.asarray(Image.open(glob.glob(D+f+'*')[0]).convert('RGB'))
pages={'p1':load('9a2d88df'),'p2':load('33a7fbe2'),'p3':load('f0e82b9e')}
K=4.0
pg={k:cv2.cvtColor(cv2.resize(v,None,fx=1/K*(2.97 if k=='p2' else 1),fy=1/K*(2.97 if k=='p2' else 1),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY) for k,v in pages.items()}
res={}
for f in ['12798f63','e588cf40','7570699c','682ff3a1','6df88b20','e0ecdde0','eb06e4b5','dbcb6747','3401617f']:
    c=load(f); g=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY)
    # crop 6% margin to avoid frame / labels
    h,w=g.shape; g=g[int(h*.06):int(h*.94),int(w*.06):int(w*.94)]
    best=(-1,)
    for s in np.exp(np.linspace(np.log(0.6),np.log(3.5),60)):
        t=cv2.resize(g,None,fx=s/K,fy=s/K,interpolation=cv2.INTER_AREA)
        for k,p in pg.items():
            if t.shape[0]>=p.shape[0] or t.shape[1]>=p.shape[1] or t.shape[0]<20: continue
            r=cv2.matchTemplate(p,t,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
            if mv>best[0]: best=(mv,k,s,ml[0]*K-s*w*.06,ml[1]*K-s*h*.06)
    # refine at higher res
    mv,k,s,ox,oy=best
    res[f]=dict(score=round(float(mv),3),page=k,scale_px_per_closeup_px=round(float(s),3),offset=(round(float(ox)),round(float(oy))))
    print(f,res[f],flush=True)
json.dump(res,open('c2_match.json','w'),indent=1)
