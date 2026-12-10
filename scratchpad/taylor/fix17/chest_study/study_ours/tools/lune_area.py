import json, sys, numpy as np
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
sys.path.insert(0,P+'fix17/chest_study/study_near_front/tools'); import data as NF
A3=json.load(open(P+'fix17/chest_study/study_three_quarter/work/landmarks.json'))
CF=json.load(open('work/computed_front.json'))['front']; T=json.load(open('work/front_traces.json'))
def lune(pts,N,s,sign,hb):
    u=np.array([(x-N[0])*s*sign for x,y in pts]); v=np.array([(y-N[1])*s for x,y in pts]); o=np.argsort(u); u,v=u[o],v[o]
    g=np.arange(np.ceil(u.min()),np.floor(u.max())+1); vv=np.interp(g,u,v); hbv=(hb-N[1])*s
    depth=np.clip(vv-hbv,0,None); area=float(depth.sum())
    # width at half the max depth
    half=depth.max()/2; w=float((depth>=half).sum())
    return dict(area_px2_at333=round(area), max_depth=round(float(depth.max()),1), width_at_half_depth=round(w), visible_lune_u_range=[round(float(g[0])),round(float(g[-1]))], hem_bottom_v=round(hbv,1))
res={}
res['A_58a6821a_near']=lune(NF.A['under_near'],(781,505),333/335,-1,527)
res['B_6df88b20_near']=lune(NF.B['under_near'],(650.5,498.5),333/275,-1,523.5)
res['S_strip_right']=lune(NF.S['under_R'],(849,39),333/380,-1,70)
a=A3['A']; res['A3q_9a2d88df_near']=lune(a['near_curve'],a['nip_near'],333/404,-1,a['hem_bot_near'])
b=A3['B']; res['B3q_7570699c_right']=lune(b['right_curve']+b['right_curve_hidden'],b['nip_R'],333/410,-1,b['hem_bot_R'])
s=333/331
for k in ('v14_clothed','v16_clothed'):
    r=CF[k]; u={int(x):v for x,v in T[k]['under'].items()}; h={int(x):v for x,v in T[k]['hem'].items()}
    lx=r['undercurve_lateral_end'][0]; mx=r['undercurve_medial_end'][0]
    dep=np.array([max(0,u[x]['y']-h[x]['bot']) for x in range(lx,mx+1)])*s
    half=dep.max()/2
    res['OURS_'+k]=dict(area_px2_at333=round(float(dep.sum())*s), max_depth=round(float(dep.max()),1), width_at_half_depth=round(float((dep>=half).sum())*s), visible_lune_u_range=[round((lx-709)*s),round((mx-709)*s)], note='true hem bottom path used (falls laterally), medial end closed vertically to the hem')
    # also with a flat hem at the nipple-column level, to separate hem path from curve shape
    hb=h[709]['bot']; dep2=np.array([max(0,u[x]['y']-hb) for x in range(lx,mx+1)])*s
    res['OURS_'+k]['area_if_hem_flat_at_nipple_level']=round(float(dep2.sum())*s)
json.dump(res,open('work/lune_area.json','w'),indent=1)
for k,v in res.items(): print(k,v)
