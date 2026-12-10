"""Measure v14 herleft interior-line core colours (darkest 25 % of centre samples) on bare and clothed."""
import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as D
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
refs=[('abline',[(730,865),(724,900),(717,940),(711,980),(707,1010)]),
      ('abline_lower',[(717,940),(711,980),(707,1010)]),
      ('serratus',[(800,686),(785,704),(766,724)]),
      ('malleolus',[(912,2234),(917,2266),(905,2295)]),
      ('groin_upper',[(707,1010),(705,1031),(707,1060),(709,1087)])]
for kind in ['bare','clothed']:
    img=D.load_rgb(T+f'fix14/herleft/{kind}_v14.png').astype(float); Lm=D.luma(img)
    for nm,pts in refs:
        C,_=D.curve_points({'curve':'spline','points':[list(p) for p in pts]},0.05)
        seg=np.hypot(*np.diff(C,axis=0).T); s=np.concatenate([[0],np.cumsum(seg)])
        ss=np.arange(1,s[-1]-1,0.5); P=np.stack([np.interp(ss,s,C[:,0]),np.interp(ss,s,C[:,1])],1)
        tg=np.gradient(P,axis=0); tg/=np.hypot(*tg.T)[:,None]; N=np.stack([-tg[:,1],tg[:,0]],1)
        Pc,_=D.refine_centres(Lm,P,N,half=2.5)
        f=lambda Q: np.stack([ndi.map_coordinates(img[...,c],[Q[:,1],Q[:,0]],order=1) for c in range(3)],1)
        core=f(Pc); sk=(f(Pc+4.5*N)+f(Pc-4.5*N))/2; dep=D.luma(sk)-D.luma(core)
        k=np.argsort(-dep)[:max(3,len(dep)//4)]
        print(kind,f'{nm:13s}','core',np.round(core[k].mean(0)).astype(int),'skin',np.round(sk[k].mean(0)).astype(int),'depth',round(float(dep[k].mean()),1))
