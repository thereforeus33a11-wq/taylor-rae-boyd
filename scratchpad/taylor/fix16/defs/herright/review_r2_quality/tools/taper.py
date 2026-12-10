# taper of new lines vs v14 lines: distance from each visible tip to 80% of peak (depth and area), on composite minus base for new lines
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T+'/fix16/defs/tools'); import deflib as dl
D=T+'/fix16/defs/herright'
k=sys.argv[1]
b=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')).astype(float)
c=np.array(Image.open(f'{D}/{k}_v16defs.png').convert('RGB')).astype(float)
Lb,Lc=dl.luma(b),dl.luma(c)
def prof(L, C, refine=False, Lsub=None):
    seg=np.linalg.norm(np.diff(C,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(0,s[-1],0.5)
    P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
    tg=np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
    N=np.stack([-tg[:,1],tg[:,0]],1)
    if refine: P,_=dl.refine_centres(L,P,N,half=2.5)
    t=np.arange(-4,4.01,0.25)
    pr=dl.sample_lines(L,P,N,t)
    if Lsub is not None:
        drop=dl.sample_lines(Lsub,P,N,t)-pr
    else:
        sk=np.maximum(np.median(pr[:,:4],1),np.median(pr[:,-4:],1))
        drop=np.clip(np.minimum(np.median(pr[:,:4],1),np.median(pr[:,-4:],1))[:,None]-pr,0,None)
    depth=drop[:,np.abs(t)<=1.5].max(1); area=drop.clip(0).sum(1)*0.25
    return ss, ndi.uniform_filter1d(depth,5,mode='nearest'), ndi.uniform_filter1d(area,5,mode='nearest')
def tip80(ss,v,thr_vis=0.15):
    pk=v.max(); vis=np.nonzero(v>=thr_vis*pk)[0]; i0,i1=vis[0],vis[-1]
    a=np.nonzero(v>=0.8*pk)[0]
    return round(ss[a[0]]-ss[i0],1), round(ss[i1]-ss[a[-1]],1)
items=json.load(open(f'{D}/{k}_strokes.json'))['items']
print('name: depth80 (start,end) | area80 (start,end) | len')
for it in items:
    if it['type']!='line': continue
    C,_=dl.curve_points(it)
    ss,dp,ar=prof(Lc,C,Lsub=Lb)
    if dp.max()<3: print(it['name'],'not visible'); continue
    print(f"{it['name']:24s} depth80 {tip80(ss,dp)} area80 {tip80(ss,ar)} len {ss[-1]:.0f}")
refs={'v14 serratus':[(866,689),(886,712),(907,736)],'v14 elbow':[(734,783),(736,800),(738,819)],
      'v14 oblique':[(934,868),(940,920),(948,980),(956,1040),(957,1062)]}
for n,pts in refs.items():
    C=dl._catmull_rom(np.array(pts,float))
    ss,dp,ar=prof(Lb,C,refine=True)
    print(f"{n:24s} depth80 {tip80(ss,dp)} area80 {tip80(ss,ar)} len {ss[-1]:.0f}")
