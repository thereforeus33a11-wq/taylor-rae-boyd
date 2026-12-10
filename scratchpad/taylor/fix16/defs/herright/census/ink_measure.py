import sys, numpy as np, json
sys.path.insert(0,'../../tools')
import deflib as dl
from scipy import ndimage as ndi
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/'
M='../../tools/masks/'
boxes={'serratus':(868,685,925,750,25),'oblique_side_abdomen':(925,860,965,1062,25),'groin_crease':(945,1025,992,1190,25),
'underbust_fold':(870,615,1000,662,25),'elbow':(722,772,752,832,25),'ankle_bone':(732,2215,785,2305,25),
'gluteal_fold':(694,1286,732,1306,12),'knee_back_mark':(742,1620,778,1708,12),'kneecap_low_mark':(822,1688,852,1748,12),
'arm_front_contour':(812,495,852,672,25)}
out={}
for kind in ['bare','clothed']:
    a=dl.load_rgb(V+'%s_v14.png'%kind).astype(float); L=dl.luma(a); D=dl.darkness(L,9)
    skin=dl.load_mask(M+'herright_%s_skin.png'%kind)
    reg0=ndi.binary_erosion(skin,iterations=2)
    for name,(x0,y0,x1,y1,thr) in boxes.items():
        reg=np.zeros_like(reg0); reg[y0:y1,x0:x1]=True; reg&=reg0
        m,pts,cand=dl.measure_region(a,reg,L=L,D=D,dthr=thr,min_len=8)
        if m is None:
            out[(kind,name)]=None; print(kind,name,'none'); continue
        ok=m['ok']
        st=dl.line_stats(m,ink_L=9.0)
        core=np.median(m['core_rgb'][ok],0) if ok.sum() else None
        darkest=None
        if ok.sum():
            Lc=m['Lc'][ok]; sel=Lc<=np.percentile(Lc,15); darkest=np.median(m['core_rgb'][ok][sel],0)
        # length from skeleton points
        ys,xs=np.nonzero(cand)
        print(kind,name,'n',st.get('n'),'cand px',int(cand.sum()),'bbox',(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None,
              'edge_w med %.2f p75 %.2f'%(st.get('edge_w_median',np.nan),st.get('edge_w_p75',np.nan)) if st.get('n') else '',
              'fwhm %.2f p90 %.2f'%(st.get('fwhm_median',np.nan),st.get('fwhm_p90',np.nan)) if st.get('n') else '',
              'cov_w med %.2f p90 %.2f'%(st.get('cov_w_median',np.nan),st.get('cov_w_p90',np.nan)) if st.get('n') else '',
              'core med',None if core is None else core.astype(int).tolist(),'core darkest15',None if darkest is None else darkest.astype(int).tolist(),
              'Dmax %.0f'%D[reg].max())
