import sys, json; sys.path.insert(0,'.')
import numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_near_front/tools')
from R_data import R
import importlib.util
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
NF=load('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_near_front/tools/data.py','nfdata')
TQ=json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_three_quarter/work/landmarks.json'))
hem=json.load(open('../work/R_hemtrace.json'))
def curve_metrics(N,hem_top,hem_bot,curve,medial_sign,medial_end,lateral_end,band):
    """frame: x right, y down, hem horizontal. medial_sign=+1 if medial is +x."""
    cx=np.array([p[0] for p in curve],float); cy=np.array([p[1] for p in curve],float)
    o=np.argsort(cx); fold=float(np.interp(N[0],cx[o],cy[o]))
    nf=fold-N[1]
    k=cy>=cy.max()-1.0; low=(float(cx[k].mean()),float(cy.max()))
    A=np.array(lateral_end,float); B=np.array(medial_end,float); ch=B-A; L=np.linalg.norm(ch)
    nrm=np.array([-ch[1],ch[0]])/L
    if nrm[1]<0: nrm=-nrm
    dep=max(float(np.dot(np.array(p)-A,nrm)) for p in curve)
    pos=abs(B[0]-N[0])/abs(B[0]-A[0])
    return dict(NF=nf, hem_top_frac=(hem_top-N[1])/nf, hem_bot_frac=(hem_bot-N[1])/nf, exposed=fold-hem_bot,
                exposed_frac=(fold-hem_bot)/nf, exposed_per_band=(fold-hem_bot)/band, nip_hem_per_band=(hem_top-N[1])/band,
                low_offset_frac=medial_sign*(low[0]-N[0])/nf, chord=L, depth_per_halfchord=dep/(L/2), nip_pos_from_medial=pos,
                norm_curve=[(medial_sign*(x-N[0])/nf,(y-N[1])/nf) for x,y in curve],
                hem_levels=((hem_top-N[1])/nf,(hem_bot-N[1])/nf))
out={}
# R in hem frame (-17 deg)
t=np.radians(R['hem_ref_deg']); d=np.array([np.cos(t),np.sin(t)]); n=np.array([-np.sin(t),np.cos(t)])
T=lambda p:(float(np.dot(p,d)),float(np.dot(p,n)))
hu=np.array([T((h[0],h[1]))[0] for h in hem]); hv=np.array([T((h[0],h[1]))[1] for h in hem])
bu=np.array([T((h[0],h[2]))[0] for h in hem]); bv=np.array([T((h[0],h[2]))[1] for h in hem])
Nn=T(R['N'][:2]); o=np.argsort(hu); ht=float(np.interp(Nn[0],hu[o],hv[o])); o=np.argsort(bu); hb=float(np.interp(Nn[0],bu[o],bv[o]))
out['R 12798f63']=curve_metrics(Nn,ht,hb,[T(p) for p in R['under_near']],+1,T(R['near_medial_end']),T(R['near_lateral_end']),16.4)
A=NF.A; out['A 58a6821a']=curve_metrics(A['near_N'][:2],A['hem_top_at_N'],A['hem_bot_at_N'],A['under_near'],-1,A['under_near'][0],A['under_near'][-1],12)
B=NF.B; out['B 6df88b20']=curve_metrics(B['near_N'][:2],B['hem_top_at_N'],B['hem_bot_at_N'],B['under_near'],-1,B['under_near'][0],B['under_near'][-1],10)
b=TQ['B']; cur=b['right_curve']+b['right_curve_hidden']
out['S 7570699c']=curve_metrics(b['nip_R'],b['hem_top_R'],b['hem_bot_R'],cur,-1,b['right_medial_end'],b['right_lateral_end'],13.5)
a=TQ['A']; out['TR 9a2d88df near']=curve_metrics(a['nip_near'],a['hem_top_near'],a['hem_bot_near'],a['near_curve'],-1,a['near_medial_end'],a['near_lateral_end'],14.5)
for k,v in out.items():
    print(k,{kk:(round(vv,3) if isinstance(vv,float) else '') for kk,vv in v.items() if kk not in('norm_curve','hem_levels')})
json.dump(out,open('../work/compare.json','w'),indent=1)
