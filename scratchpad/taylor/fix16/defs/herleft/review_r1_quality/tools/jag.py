import numpy as np, json
from PIL import Image
from scipy.ndimage import median_filter
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'; H=T+'/fix16/defs/herleft'
base=np.asarray(Image.open(f'{T}/fix14/herleft/bare_v14.png').convert('RGB')).astype(float)@[0.299,0.587,0.114]
comp=np.asarray(Image.open(f'{H}/bare_v16defs.png').convert('RGB')).astype(float)@[0.299,0.587,0.114]
ink=np.asarray(Image.open(f'{H}/out/r1_bare_defs_ink.png'))[...,3].astype(float)/255
def jag(dark,box,axis):
    x0,y0,x1,y1=box; D=dark[y0:y1,x0:x1]
    if axis=='v': # near-vertical: centroid per row
        idx=np.arange(x1-x0); rows=[]
        for r in range(D.shape[0]):
            w=np.clip(D[r],0,None); w=np.where(w>0.15*w.max(),w,0) if w.max()>0 else w
            if w.sum()<0.3*D.max(): continue
            rows.append((r,(w*idx).sum()/w.sum(),w.max()))
    else:
        idx=np.arange(y1-y0); rows=[]
        for cc in range(D.shape[1]):
            w=np.clip(D[:,cc],0,None); w=np.where(w>0.15*w.max(),w,0) if w.max()>0 else w
            if w.sum()<0.3*D.max(): continue
            rows.append((cc,(w*idx).sum()/w.sum(),w.max()))
    r=np.array(rows); n=len(r); a=int(n*.15); b=int(n*.85); r=r[a:b]
    p=np.polyfit(r[:,0],r[:,1],3); res=r[:,1]-np.polyval(p,r[:,0])
    pk=r[:,2]; 
    return np.sqrt((res**2).mean()), pk.std()/pk.mean()
def bgdark(box):
    x0,y0,x1,y1=box; pad=6
    sub=base[y0-pad:y1+pad,x0-pad:x1+pad]; bg=median_filter(sub,size=11)
    return None, (bg-sub)
# v14 references (use local darkness = median bg - luma), restricted to box
refs={'v14 serratus 45deg':((768,688,798,722),'h'),'v14 ab/hip line':((705,900,728,1000),'v'),'v14 groin upper':((700,1015,714,1080),'v'),'v14 malleolus':((906,2238,920,2262),'v'),'v14 elbow stroke':((922,788,932,816),'v')}
for n,(box,ax) in refs.items():
    x0,y0,x1,y1=box; pad=6
    sub=base[y0-pad:y1+pad,x0-pad:x1+pad]; bg=median_filter(sub,size=11); d=(bg-sub)
    full=np.zeros_like(base); full[y0-pad:y1+pad,x0-pad:x1+pad]=d
    j,pv=jag(full,box,ax); print(f'{n:26s} centroid residual rms {j:.3f} px   peak darkness cv {pv:.3f}')
news={'rib_margin':((720,786,758,834),'h'),'ribcage_edge_upper':((679,700,704,758),'v'),'thigh_IT_groove':((848,1400,866,1530),'v'),'calf_lateral_groove':((882,1825,898,1955),'v'),'vastus_above_knee':((831,1585,852,1604),'h'),'gastrocnemius_edge':((932,1968,954,1985),'h'),'knee_back_crease':((895,1630,906,1678),'v'),'knee_patellar_back':((818,1700,834,1745),'v'),'collarbone':((773,509,808,521),'h'),'glute_fold_crease':((935,1288,962,1300),'h'),'tendon tick':((920,1684,929,1697),'h')}
for n,(box,ax) in news.items():
    j,pv=jag(ink,box,ax); print(f'NEW {n:22s} centroid residual rms {j:.3f} px   peak alpha cv {pv:.3f}')
