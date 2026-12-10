import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as D
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
H=T+'fix16/defs/herleft/'
kind=sys.argv[1]
base=D.load_rgb(T+f'fix14/herleft/{kind}_v14.png').astype(float)
comp=D.load_rgb(H+f'{kind}_v16defs.png').astype(float)
items=json.load(open(H+f'{kind}_strokes.json'))['items']
refs=[('v14_abline',[(730,865),(724,900),(717,940),(711,980),(707,1010)]),
      ('v14_serratus',[(800,686),(785,704),(766,724)]),
      ('v14_malleolus',[(912,2234),(917,2266),(905,2295)]),
      ('v14_groin_upper',[(707,1010),(705,1031),(707,1060),(709,1087)])]
if kind=='bare': refs.append(('v14_armfront',[(822,539),(826,580),(830,617)]))
def samples(img,pts,off=4.5):
    C,_=D.curve_points({'curve':'spline','points':[list(p) for p in pts]},0.05)
    seg=np.hypot(*np.diff(C,axis=0).T); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(1,s[-1]-1,0.5)
    P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
    tg=np.gradient(P,axis=0); tg/=np.hypot(*tg.T)[:,None]; N=np.stack([-tg[:,1],tg[:,0]],1)
    L=D.luma(img); Pc,_=D.refine_centres(L,P,N,half=2.5)
    f=lambda Q: np.stack([ndi.map_coordinates(img[...,c],[Q[:,1],Q[:,0]],order=1) for c in range(3)],1)
    core=f(Pc); sk=(f(Pc+off*N)+f(Pc-off*N))/2
    return core,sk
def lab(a): return D.srgb_to_lab(a)
def stats(core,sk):
    r=core/np.maximum(sk,1); gd=1-r[:,1]; warm=r[:,0]-r[:,2]
    lc=lab(core); ls=lab(sk); dC=np.hypot(lc[:,1],lc[:,2])-np.hypot(ls[:,1],ls[:,2]); dL=ls[:,0]-lc[:,0]
    return gd,warm,dL,dC,lc
R=[];
for nm,pts in refs:
    c,s=samples(base,pts); R.append((nm,)+stats(c,s))
refgd=np.concatenate([r[1] for r in R]); refw=np.concatenate([r[2] for r in R]); refdL=np.concatenate([r[3] for r in R]); refdC=np.concatenate([r[4] for r in R])
bins=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.9]
print('v14 interior lines: warmth (ratioR-ratioB) and chroma change dC*, binned by G-darkening (1-ratioG)')
for a,b in zip(bins[:-1],bins[1:]):
    k=(refgd>=a)&(refgd<b)
    if k.sum()>3: print(f'  gd {a:.1f}-{b:.1f}: n {k.sum():4d} warmth med {np.median(refw[k]):.3f}  dC* med {np.median(refdC[k]):6.1f}  dL* med {np.median(refdL[k]):5.1f}')
print('NEW lines (composite), same binning; deficit = new warmth - v14 warmth at same gd')
for it in items:
    if it['type']!='line': continue
    c,s=samples(comp,it['points']); gd,w,dL,dC,lc=stats(c,s)
    out=[]
    for a,b in zip(bins[:-1],bins[1:]):
        k=(gd>=a)&(gd<b); kr=(refgd>=a)&(refgd<b)
        if k.sum()>3 and kr.sum()>3:
            out.append(f'gd{a:.1f}: n{k.sum()} warm {np.median(w[k]):.3f} (v14 {np.median(refw[kr]):.3f}) dC* {np.median(dC[k]):5.1f} (v14 {np.median(refdC[kr]):5.1f})')
    print(' ',it['name']); [print('     ',o) for o in out]
