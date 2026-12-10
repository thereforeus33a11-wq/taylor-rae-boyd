import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as D
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
H=T+'fix16/defs/herleft/'
kind=sys.argv[1]
comp=D.load_rgb(H+f'{kind}_v16defs.png').astype(float); base=D.load_rgb(T+f'fix14/herleft/{kind}_v14.png').astype(float)
items=json.load(open(H+f'{kind}_strokes.json'))['items']
refs=[('v14_abline',[(730,865),(724,900),(717,940),(711,980),(707,1010)],base),('v14_serratus',[(800,686),(785,704),(766,724)],base),('v14_groin_upper',[(707,1010),(705,1031),(707,1060),(709,1087)],base),('v14_malleolus',[(912,2234),(917,2266),(905,2295)],base)]
L=[(it['name'],it['points'],comp) for it in items if it['type']=='line']+refs
for nm,pts,img in L:
    C,_=D.curve_points({'curve':'spline','points':[list(p) for p in pts]},0.05)
    seg=np.hypot(*np.diff(C,axis=0).T); s=np.concatenate([[0],np.cumsum(seg)])
    ss=np.arange(2,s[-1]-2,0.5)
    P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
    tg=np.gradient(P,axis=0); tg/=np.hypot(*tg.T)[:,None]; N=np.stack([-tg[:,1],tg[:,0]],1)
    Lm=D.luma(img); Pc,_=D.refine_centres(Lm,P,N,half=2.0)
    m=D.measure_profiles(img,Pc,N,half=7,min_depth=15,L=Lm)
    ok=m['ok']
    if ok.sum()<3: print(nm,'few valid',ok.sum()); continue
    el=m['ewl'][ok]; er=m['ewr'][ok]
    crisp=np.minimum(el,er); soft=np.maximum(el,er)
    print(f"{nm:24s} n{ok.sum():3d} ew left med {np.median(el):.2f} right med {np.median(er):.2f} | crisper side med {np.median(crisp):.2f} p75 {np.percentile(crisp,75):.2f} | softer side med {np.median(soft):.2f} p75 {np.percentile(soft,75):.2f} | fwhm med {np.nanmedian(m['fwhm'][ok]):.2f}")
