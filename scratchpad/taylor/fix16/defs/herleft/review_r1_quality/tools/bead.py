import numpy as np, json, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herleft/review_r1_quality/tools')
from prof import *
from scipy.signal import find_peaks
from scipy.optimize import minimize
k='bare'
comp=L(np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB')))
base=L(np.asarray(Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')))
def refine(img,pts):
    # snap polyline points to local luma minimum along the normal (for v14 refs)
    xs,ys,nx,ny,s=curve(pts,1.0)
    o,P=profile(img,xs,ys,nx,ny,4)
    off=o[np.argmin(P,1)]
    # smooth offsets
    off=np.convolve(off,np.ones(9)/9,'same')
    return np.c_[xs+off*nx,ys+off*ny][::4]
def stats(img,pts,name,refit=False):
    if refit: pts=refine(img,pts)
    r=analyse(img,base,pts)
    dep=r[:,4]; n=len(dep); a=int(n*0.2); b=int(n*0.8)
    pl=dep[a:b]
    # high-frequency ripple: dep minus 9px moving average
    sm=np.convolve(pl,np.ones(19)/19,'same')
    rip=(pl-sm)[10:-10]
    print(f'{name:28s} plateau depth mean {pl.mean():5.1f} ripple sd {rip.std():4.1f} ripple/mean {rip.std()/max(pl.mean(),1):.3f} p2p {np.ptp(rip):5.1f} fwhm med {np.nanmedian(r[a:b,5]):.2f} sd {np.nanstd(r[a:b,5]):.2f}')
refs={'v14 ab/hip line':[(730,865),(724,900),(717,940),(711,980),(707,1010)],
 'v14 serratus':[(800,686),(785,704),(766,724)],
 'v14 groin upper':[(707,1010),(705,1031),(707,1060),(709,1087)],
 'v14 malleolus a':[(912,2234),(917,2266)],
 'v14 arm-front overlap':[(822,539),(826,580),(830,617)],
}
for nm,p in refs.items(): stats(base,p,nm,refit=True)
d=json.load(open(f'{H}/{k}_strokes.json'))
for it in d['items']:
    if it['type']=='line': stats(comp,it['points'],it['name'])
