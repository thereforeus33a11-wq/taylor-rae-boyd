"""Measure herright v14's own secondary-line core colours (darkest 30% of valid profiles) per line box."""
import sys, numpy as np
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools'); import deflib as dl
BOX={'serratus':(864,686,910,740),'oblique':(930,868,964,1064),'elbow':(728,780,744,822),'malleolus':(738,2226,764,2300),
     'underbust':(880,612,985,652),'groin':(952,1015,988,1170)}
for kind in ['bare','clothed']:
    b=dl.load_rgb(f'{T}/fix14/herright/{kind}_v14.png'); fm=dl.figure_masks(b)
    for k,(x0,y0,x1,y1) in BOX.items():
        reg=np.zeros(b.shape[:2],bool); reg[y0:y1,x0:x1]=True; reg&=fm['skin']
        m,pts,_=dl.measure_region(b,reg,min_len=8)
        if m is None: print(kind,k,'none'); continue
        st=dl.line_stats(m,11.0); ok=m['ok']
        if ok.sum()==0: print(kind,k,'no valid'); continue
        Lc=m['Lc'][ok]; thr=np.percentile(Lc,30); pick=ok.copy(); pick[ok]=Lc<=thr
        rgb=np.median(m['core_rgb'][pick],0); med=np.median(m['core_rgb'][ok],0)
        print(f"{kind:8s}{k:10s} n={st['n']:3d} core30%={tuple(np.round(rgb).astype(int))} median={tuple(np.round(med).astype(int))} fwhm={st['fwhm_median']:.2f} edge={st['edge_w_median']:.2f} depth={st['depth_median']:.1f} cov={st.get('cov_w_median',0):.2f} skinL={st['skin_L_median']:.0f}")
