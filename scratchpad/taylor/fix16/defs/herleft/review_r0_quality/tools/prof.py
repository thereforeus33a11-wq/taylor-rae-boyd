import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as D
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
H=T+'fix16/defs/herleft/'
kind=sys.argv[1] if len(sys.argv)>1 else 'bare'
base=D.load_rgb(T+f'fix14/herleft/{kind}_v14.png').astype(float)
comp=D.load_rgb(H+f'{kind}_v16defs.png').astype(float)
items=json.load(open(H+f'{kind}_strokes.json'))['items']
refs=[('v14_abline',[(730,865),(724,900),(717,940),(711,980),(707,1010)]),
      ('v14_serratus',[(800,686),(785,704),(766,724)]),
      ('v14_malleolus',[(912,2234),(917,2266),(905,2295)]),
      ('v14_groin_upper',[(707,1010),(705,1031),(707,1060),(709,1087)])]
def lab(rgb): return D.srgb_to_lab(np.asarray(rgb,float)[None])[0]
def analyse(img, pts, name, spacing=1.0, skin_off=4.5):
    item={'curve':'spline','points':[list(p) for p in pts]}
    C,_s=D.curve_points(item, spacing=0.05)
    # resample at 'spacing'
    seg=np.hypot(*np.diff(C,axis=0).T); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(2, s[-1]-2, spacing)
    P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
    tg=np.gradient(P,axis=0); tg/=np.hypot(*tg.T)[:,None]; N=np.stack([-tg[:,1],tg[:,0]],1)
    L=D.luma(img)
    Pc,tm=D.refine_centres(L,P,N,half=2.0)
    m=D.measure_profiles(img,Pc,N,half=7,min_depth=6,L=L)
    # skin colour at +-skin_off
    def samp(Q): return np.stack([ndi.map_coordinates(img[...,c],[Q[:,1],Q[:,0]],order=1) for c in range(3)],1)
    core=samp(Pc); sk=(samp(Pc+skin_off*N)+samp(Pc-skin_off*N))/2
    Lc=L[np.clip(Pc[:,1].round().astype(int),0,None),np.clip(Pc[:,0].round().astype(int),0,None)]
    depth=D.luma(sk)-D.luma(core)
    ok=m['ok']
    n=len(P); thirds=[slice(0,n//3),slice(n//3,2*n//3),slice(2*n//3,n)]
    res={'name':name,'len':round(float(s[-1]),1),'n':n,'valid':int(ok.sum())}
    # take darkest 25% of samples (core region)
    k=np.argsort(-depth)[:max(3,n//4)]
    cr=core[k].mean(0); skr=sk[k].mean(0)
    res['core_rgb']=[int(v) for v in cr]; res['skin_rgb']=[int(v) for v in skr]
    res['ratio']=[round(float(a/b),2) for a,b in zip(cr,skr)]
    lc=lab(cr); ls=lab(skr)
    res['core_Lab']=[round(float(v),1) for v in lc]; res['chroma_core']=round(float(np.hypot(lc[1],lc[2])),1)
    res['chroma_skin']=round(float(np.hypot(ls[1],ls[2])),1)
    res['hue_core']=round(float(np.degrees(np.arctan2(lc[2],lc[1]))),1)
    res['depth_max']=round(float(depth.max()),1); res['depth_p75']=round(float(np.percentile(depth,75)),1)
    if ok.sum():
        ew=np.concatenate([m['ewl'][ok],m['ewr'][ok]])
        res['fwhm_med']=round(float(np.nanmedian(m['fwhm'][ok])),2); res['fwhm_max']=round(float(np.nanmax(m['fwhm'][ok])),2)
        res['ew_med']=round(float(np.nanmedian(ew)),2); res['ew_p75']=round(float(np.nanpercentile(ew,75)),2)
        res['ew_asym_med']=round(float(np.nanmedian(np.abs(m['ewl'][ok]-m['ewr'][ok]))),2)
    # depth along arc (for beading): sample every 1px
    res['depth_along']=[int(round(v)) for v in depth]
    res['centre_off']=[round(float(v),2) for v in tm]
    return res
out=[]
for it in items:
    if it['type']!='line': continue
    out.append(analyse(comp,it['points'],'NEW '+it['name']))
    out.append(analyse(base,it['points'],'  (v14 same path) '+it['name']))
for nm,pts in refs: out.append(analyse(base,pts,nm))
json.dump(out,open(H+f'review_r0_quality/prof_{kind}.json','w'),indent=1)
for r in out:
    r=dict(r); da=r.pop('depth_along'); co=r.pop('centre_off')
    print(json.dumps(r))
    print('   depth along:',da)
json.dump(out,open(H+f'review_r0_quality/prof_{kind}.json','w'),indent=1)
