import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import savgol_filter
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
kind=sys.argv[1] if len(sys.argv)>1 else 'bare'
F=np.array(Image.open(f'{H}/{kind}_v16defs.png').convert('RGB')).astype(float)
B=np.array(Image.open(f'{T}/fix14/herleft/{kind}_v14.png').convert('RGB')).astype(float)
INK=np.array(Image.open(f'{H}/r2/out/r2_{kind}_defs_ink.png').convert('RGBA')).astype(float)[...,3]/255
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
LF=luma(F); LB=luma(B)
def analyse(L,C,name,refine=True,half=4.0):
    # C dense centreline at ~0.5 px
    d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
    N=np.stack([-d[:,1],d[:,0]],1)
    if refine:
        C,_=dl.refine_centres(L,C,N,half=1.5,step=0.05)
    t=np.arange(-half,half+0.01,0.1)
    prof=dl.sample_lines(L,C,N,t)
    skin=np.median(np.concatenate([prof[:,:8],prof[:,-8:]],1),1)
    core=prof[:,len(t)//2-15:len(t)//2+16].min(1)
    depth=skin-core
    # fwhm
    fw=[]
    for i in range(len(C)):
        p=prof[i]; h=skin[i]-depth[i]/2
        below=np.nonzero(p<h)[0]
        fw.append((below[-1]-below[0]+1)*0.1 if len(below) else 0)
    fw=np.array(fw)
    # per-pixel peak: nearest-pixel min across normal (no interpolation) to see pixel-level beading
    pk=[]
    for i in range(len(C)):
        xs=np.round(C[i,0]+np.arange(-2,3)*N[i,0]).astype(int); ys=np.round(C[i,1]+np.arange(-2,3)*N[i,1]).astype(int)
        pk.append(skin[i]-L[ys,xs].min())
    pk=np.array(pk)
    return C,depth,fw,pk,skin
def resid(v,win):
    if len(v)<win+2: return np.nan
    sm=savgol_filter(v,win|1,2)
    return float(np.sqrt(np.mean((v-sm)**2)))
def report(name,C,depth,fw,pk,skin):
    n=len(depth); core=slice(n//5,4*n//5)
    md=float(np.median(depth[core])); mx=float(depth.max())
    r_d=resid(depth,21); r_pk=resid(pk,21)
    print(f'{name:28s} len {n*0.5:6.1f}px depth med {md:5.1f} max {mx:5.1f} | fwhm med {np.median(fw[core]):4.2f} | interp-depth resid {r_d:4.2f} ({r_d/max(md,1)*100:4.1f}%) | pixel-peak resid {r_pk:4.2f} ({r_pk/max(np.median(pk[core]),1)*100:4.1f}%) | skin {np.median(skin):5.1f}')
    return dict(name=name,len=n*0.5,depth_med=md,depth_max=mx,fwhm=float(np.median(fw[core])),resid_interp_pct=r_d/max(md,1)*100,resid_pix_pct=r_pk/max(np.median(pk[core]),1)*100,depth=depth.tolist(),pk=pk.tolist(),fw=fw.tolist())
def dense(P,spacing=0.5):
    P=np.asarray(P,float)
    seg=np.linalg.norm(np.diff(P,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(0,s[-1],spacing)
    return np.stack([np.interp(ss,s,P[:,0]),np.interp(ss,s,P[:,1])],1)
out=[]
print('--- v14 reference interior lines (on v14)')
refs={'v14 ab/hip line':[(730,865),(724,900),(717,940),(711,980),(707,1010)],
      'v14 serratus':[(800,686),(785,704),(766,724)],
      'v14 malleolus':[(912,2234),(917,2266),(905,2295)],
      'v14 elbow stroke':[(926,790),(927,802),(928,815)],
      'v14 arm-front overlap':[(822,539),(826,580),(830,617)] if kind=='bare' else None}
for k,P in refs.items():
    if P is None: continue
    C=dense(dl._catmull_rom(np.array(P,float),n_per=40),0.5)
    r=analyse(LB,C,k); out.append(report(k,*r))
print('--- new strokes (on v16defs)')
S=json.load(open(f'{H}/{kind}_strokes.json'))['items']
for it in S:
    if it['type']!='line': continue
    C,s=dl.curve_points(it,spacing=0.5)
    r=analyse(LF,C,it['name'],refine=False)
    out.append(report(it['name'],*r))
json.dump(out,open(f'{H}/review_r2_quality/rq/alongline_{kind}.json','w'))
