"""Try ink colours for chosen items; report binned warmth vs v14 (same method as review_r0_quality/tools/warmth.py)."""
import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as D, defline
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
H=T+'fix16/defs/herleft/'
kind=sys.argv[1]; target=sys.argv[2].split(','); cands=[tuple(map(float,c.split('/'))) for c in sys.argv[3:]]
base=D.load_rgb(T+f'fix14/herleft/{kind}_v14.png')
data=json.load(open(H+f'{kind}_strokes.json'))
refs=[[(730,865),(724,900),(717,940),(711,980),(707,1010)],[(800,686),(785,704),(766,724)],
      [(912,2234),(917,2266),(905,2295)],[(707,1010),(705,1031),(707,1060),(709,1087)]]
if kind=='bare': refs.append([(822,539),(826,580),(830,617)])
def samples(img,pts,off=4.5):
    C,_=D.curve_points({'curve':'spline','points':[list(p) for p in pts]},0.05)
    seg=np.hypot(*np.diff(C,axis=0).T); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(1,s[-1]-1,0.5); P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
    tg=np.gradient(P,axis=0); tg/=np.hypot(*tg.T)[:,None]; N=np.stack([-tg[:,1],tg[:,0]],1)
    L=D.luma(img); Pc,_=D.refine_centres(L,P,N,half=2.5)
    f=lambda Q: np.stack([ndi.map_coordinates(img[...,c],[Q[:,1],Q[:,0]],order=1) for c in range(3)],1)
    core=f(Pc); sk=(f(Pc+off*N)+f(Pc-off*N))/2
    r=core/np.maximum(sk,1); return 1-r[:,1], r[:,0]-r[:,2], D.luma(sk)-D.luma(core)
bf=base.astype(float)
R=[samples(bf,p) for p in refs]; rg=np.concatenate([r[0] for r in R]); rw=np.concatenate([r[1] for r in R])
bins=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.9]
fm=D.figure_masks(base)
from defline import render
prot=np.zeros(base.shape[:2],bool); prot[:473]=True
for c in cands:
    d=json.loads(json.dumps(data))
    for it in d['items']:
        if it['name'] in target: it['color']=list(c[:3]); 
        if it['name'] in target and len(c)>3: it['opacity']=c[3]
    out=render(base,d,protect=prot,view='herleft',kind=kind,fm=fm,quiet=True)
    comp=out['composite'].astype(float)
    for it in d['items']:
        if it['name'] not in target: continue
        g,w,dep=samples(comp,it['points']); s=[]
        worst=0
        for a,b in zip(bins[:-1],bins[1:]):
            k=(g>=a)&(g<b); kr=(rg>=a)&(rg<b)
            if k.sum()>=5 and kr.sum()>3:
                dv=np.median(w[k])-np.median(rw[kr]); worst=max(worst,abs(dv)); s.append(f'{a:.1f}:{dv:+.3f}(n{k.sum()})')
        print(c, it['name'], 'maxdepth %.0f'%dep.max(), 'worst %.3f'%worst, ' '.join(s))
