import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools'); import deflib as dl
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1] if len(sys.argv)>1 else 'bare'
base=dl.load_rgb(f'{T}/fix14/herright/{kind}_v14.png').astype(float)
comp=dl.load_rgb(sys.argv[2] if len(sys.argv)>2 else f'{T}/fix16/defs/herright/out/{kind}_defs_composite.png').astype(float)
Lb=dl.luma(base); Lc=dl.luma(comp)
bgL=ndi.median_filter(Lb,9)
d=json.load(open(f'{T}/fix16/defs/herright/{kind}_strokes.json'))
def stat(name,C,L):
    vals=[]; cov=[]
    for x,y in C[::20]:
        xi,yi=int(round(x)),int(round(y))
        win=L[yi-2:yi+3,xi-2:xi+3]; m=win.min(); vals.append(m)
        loc=bgL[yi,xi]; cov.append(np.clip((loc-L[yi-3:yi+4,xi-3:xi+4])/max(loc-12,1),0,1).sum()/7*1)  # rough
    v=np.array(vals); return np.percentile(v,10), np.median(v)
for it in d['items']:
    if it['type']!='line': continue
    C,s=dl.curve_points(it)
    p10,med=stat(it['name'],C,Lc)
    print('%-26s core L p10 %5.1f  median %5.1f   (skin ~%d)'%(it['name'],p10,med, np.median([bgL[int(y),int(x)] for x,y in C[::50]])))
# existing v14 lines
ex={'serratus_v14':[[868,691],[886,712],[905,734]],'oblique_v14':[[934,872],[940,920],[948,980],[956,1040]],'elbow_v14':[[734,785],[736,800],[738,817]],'ankle_v14':[[741,2230],[748,2255],[756,2280]],'hipV_v14':[[957,1020],[962,1070],[968,1120]]}
for n,p in ex.items():
    C,s=dl.curve_points(dict(points=p,curve='spline'))
    p10,med=stat(n,C,Lb); print('%-26s core L p10 %5.1f  median %5.1f'%(n,p10,med))
