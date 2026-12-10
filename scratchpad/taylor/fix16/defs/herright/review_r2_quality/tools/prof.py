import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T+'/fix16/defs/tools')
import deflib as dl
D=T+'/fix16/defs/herright'
k=sys.argv[1] if len(sys.argv)>1 else 'bare'
base=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')).astype(float)
comp=np.array(Image.open(f'{D}/{k}_v16defs.png').convert('RGB')).astype(float)
Lb=dl.luma(base); Lc=dl.luma(comp)
items=json.load(open(f'{D}/{k}_strokes.json'))
items=items['items'] if isinstance(items,dict) else items
def analyse(name, L, rgb, C, refine=False, step=1.0):
    seg=np.linalg.norm(np.diff(C,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(0,s[-1],step)
    P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
    tg=np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
    N=np.stack([-tg[:,1],tg[:,0]],1)
    if refine:
        P,_=dl.refine_centres(L,P,N,half=2.5)
    m=dl.measure_profiles(rgb,P,N,L=L,min_depth=8.0)
    ok=m['ok']
    t=np.arange(-6,6.01,0.25)
    pr=dl.sample_lines(L,P,N,t)
    # skin level = median of the ends (|t|>=4)
    sk=np.median(np.concatenate([pr[:,:9],pr[:,-9:]],1),1)
    core=pr[:,np.abs(t)<=1.5].min(1)
    depth=sk-core
    # doubling: count minima deeper than 30% of depth within |t|<=4, separated >=1.5px
    dbl=0
    for i in range(len(P)):
        p=pr[i]; d=depth[i]
        if d<6: continue
        mins=[j for j in range(1,len(t)-1) if p[j]<p[j-1] and p[j]<=p[j+1] and abs(t[j])<=4 and sk[i]-p[j]>0.3*d]
        if len(mins)>=2 and (t[mins[-1]]-t[mins[0]])>=1.5: dbl+=1
    sm=ndi.uniform_filter1d(depth,7,mode='nearest')
    mod=np.std((depth-sm)[3:-3])/max(np.max(depth),1e-6) if len(depth)>8 else np.nan
    res=dict(name=name,len=round(s[-1],1),nprof=int(ok.sum()),
             ew=round(float(np.nanmedian(np.concatenate([m['ewl'][ok],m['ewr'][ok]]))),2) if ok.any() else None,
             ew_p75=round(float(np.nanpercentile(np.concatenate([m['ewl'][ok],m['ewr'][ok]]),75)),2) if ok.any() else None,
             fwhm=round(float(np.nanmedian(m['fwhm'][ok])),2) if ok.any() else None,
             depth_max=round(float(depth.max()),1), depth_med=round(float(np.median(depth[depth>0.5*depth.max()])),1),
             rel_contrast=round(float(np.max(depth/sk)),3),
             core_rgb=[int(v) for v in m['core_rgb'][np.argmax(depth)]],
             skin_rgb=[int(v) for v in m['skin_rgb'][np.argmax(depth)]],
             peak_at=round(float(ss[np.argmax(sm)]/max(s[-1],1)),2),
             mod=round(float(mod),3), doubled_profiles=dbl)
    return res, depth, ss
out=[]
for it in items:
    if it.get('type')!='line': continue
    C,s=dl.curve_points(it)
    r,depth,ss=analyse(it['name'],Lc,comp,C,refine=False)
    out.append(r)
    print(json.dumps(r))
    print('   depth along (every 3px):', ' '.join(f'{v:.0f}' for v in depth[::3]))
# v14 references
refs={'v14 serratus':[(868,691),(886,712),(905,734)],
      'v14 oblique':[(934,872),(940,920),(948,980),(956,1040),(957,1060)],
      'v14 elbow':[(734,785),(736,800),(738,817)],
      'v14 groinV':[(957,1020),(962,1070),(968,1120),(975,1150),(982,1168)],
      'v14 malleolus':[(745,2232),(750,2260),(756,2295)]}
for n,pts in refs.items():
    C=np.array(pts,float)
    C=dl._catmull_rom(C) if len(C)>2 else C
    r,depth,ss=analyse(n,Lb,base,C,refine=True)
    print(json.dumps(r)); print('   depth along (every 3px):', ' '.join(f'{v:.0f}' for v in depth[::3]))
