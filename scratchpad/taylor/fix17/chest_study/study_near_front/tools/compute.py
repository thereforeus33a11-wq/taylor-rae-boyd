import json, math, sys
sys.path.insert(0, __file__.rsplit('/',1)[0])
from data import A,B,S
import numpy as np
def dist(p,q): return math.hypot(p[0]-q[0],p[1]-q[1])
def ellipse_frac_below(top, fold, line):
    # fraction of an ellipse spanning [top,fold] vertically that lies below horizontal line y=line
    cy=(top+fold)/2; b=(fold-top)/2; t=(line-cy)/b  # t in [-1,1], positive = below centre
    t=max(-1,min(1,t))
    # area below y=cy+t*b  for unit circle: fraction = (acos(t) - t*sqrt(1-t^2))/pi
    return (math.acos(t)-t*math.sqrt(1-t*t))/math.pi
out={}
def panel(P, NS, near_far_label, extra):
    HH=P['HH']; k=333.0/HH
    N=P['near_N']
    fold=max(p[1] for p in P.get('under_near',P.get('under_R')))
    under=P.get('under_near',P.get('under_R'))
    deep=[p for p in under if p[1]>=fold-0.5]
    deep_x=sum(p[0] for p in deep)/len(deep)
    med_end=under[0]; lat_end=under[-1]
    r=dict(HH_px=HH, HH_range_px=P['HH_range'], scale_to_HH333=round(k,3), NS_px=round(NS,1))
    r['nipple_bump_near']=dict(center=N[:2], size_wh=N[2:])
    r['balls_near']=[dict(center=b[:2], size_wh=b[2:], dx_from_nipple=round(b[0]-N[0],1)) for b in P['near_balls']]
    r['nipple_to_hem_top_ink_px']=round(P['hem_top_at_N']-N[1],1)
    r['bump_bottom_to_hem_gap_px']=round(P['hem_top_at_N']-(N[1]+N[3]/2),1)
    r['hem_band_px']=P['hem_band']
    r['fold_lowest_y']=fold; r['deepest_x']=round(deep_x,1); r['deepest_minus_nipple_x']=round(deep_x-N[0],1)
    r['nipple_to_fold_px']=round(fold-N[1],1)
    r['exposed_below_hem_at_nipple_px']=round(fold-P['hem_bot_at_N'],1)
    r['exposed_fraction_of_nipple_to_fold']=round((fold-P['hem_bot_at_N'])/(fold-N[1]),2)
    r['hem_top_fraction_of_nipple_to_fold']=round((P['hem_top_at_N']-N[1])/(fold-N[1]),2)
    r['undercurve_medial_end']=med_end; r['undercurve_lateral_end_or_last_visible']=lat_end
    r['medial_half_px']=round(N[0]-med_end[0],1) if med_end[0]<N[0] else round(med_end[0]-N[0],1)
    r.update(extra)
    # normalized
    keys=['nipple_to_hem_top_ink_px','hem_band_px','nipple_to_fold_px','exposed_below_hem_at_nipple_px','medial_half_px']
    for kk in list(extra.keys()):
        if kk.endswith('_px') and isinstance(extra[kk],(int,float)): keys.append(kk)
    r['per_HH']={kk:round(r[kk]/HH,3) for kk in keys}
    r['per_NS']={kk:round(r[kk]/NS,3) for kk in keys}
    r['at_HH333_px']={kk:round(r[kk]*k,1) for kk in keys}
    r['NS_per_HH']=round(NS/HH,3)
    return r
# A
NS_A=dist(A['near_N'],A['far_bumps'][0])
top=A['crescent_top'][1]; fold=582
extraA=dict(
  breast_width_chord_near_px=843-711, breast_width_chord_far_px=681-583,
  gap_between_medial_ends_px=711-681,
  breast_top_y_lowconf=top, breast_height_lowconf_px=fold-top,
  upper_pole_fraction_lowconf=round((A['near_N'][1]-top)/(fold-top),2),
  nipple_height_above_fold_fraction_lowconf=round((fold-A['near_N'][1])/(fold-top),2),
  exposed_fraction_of_height_lowconf=round((fold-A['hem_bot_at_N'])/(fold-top),2),
  exposed_area_fraction_ellipse_model_lowconf=round(ellipse_frac_below(top,fold,A['hem_bot_at_N']),2),
  undercurve_depth_below_chord_px=round(fold-(543+538)/2,1),
  far_nipple_to_fold_px=593-528, far_exposed_px=593-547,
  pale_strip_px=[7,10], chest_width_at_nipple_px_approx=302, rib_width_at_fold_px_approx=298,
  nipple_to_navel_px=round(dist(((781+613)/2,(505+528)/2),A['navel']),1),
  far_silhouette_bulge_beyond_rib_line_px=[12,17])
out['A_58a6821a']=panel(A,NS_A,'near',extraA)
# B
NS_B=dist(B['near_N'],B['far_bumps'][0])
top=B['crescent_top'][1]; fold=550
extraB=dict(
  breast_width_chord_near_px_min=675-609, breast_width_chord_far_px=566-504,
  gap_between_medial_ends_px=609-566,
  breast_top_y_lowconf=top, breast_height_lowconf_px=fold-top,
  upper_pole_fraction_lowconf=round((B['near_N'][1]-top)/(fold-top),2),
  nipple_height_above_fold_fraction_lowconf=round((fold-B['near_N'][1])/(fold-top),2),
  exposed_fraction_of_height_lowconf=round((fold-B['hem_bot_at_N'])/(fold-top),2),
  exposed_area_fraction_ellipse_model_lowconf=round(ellipse_frac_below(top,fold,B['hem_bot_at_N']),2),
  far_nipple_to_fold_px=565-521, far_exposed_px=565-545,
  pale_strip_px=[6,12], chest_width_at_nipple_px=230, rib_width_at_fold_px=220, shoulder_width_px=333,
  nipple_to_navel_px=round(dist(((650.5+514)/2,(498.5+521)/2),B['navel']),1),
  neckV_to_nipple_line_px=round((498.5+521)/2-476,1),
  far_silhouette_bulge_beyond_rib_line_px=10)
out['B_6df88b20']=panel(B,NS_B,'near',extraB)
# S
extraS=dict(
  breast_width_chord_right_px_min=880-770, gap_between_medial_ends_px=770-706,
  left_exposed_px=round(88.3-59,1), pale_strip_px=[4,12],
  hem_centre_dip_raw_px=57-55, hem_centre_dip_derotated_px=[2.5,5])
SS=dict(S); SS['under_near']=S['under_R']
out['S_6df88b20_strip']=panel(SS,S['NS'],'right',extraS)
# ours
ours=dict(HH=333, NS=182, nipple=579, hem_top_ink=605, hem_bot=618, fold=650, breast_top=535,
  medial_ink_end=(752,645), flat_bottom_x=(696,744), centre_hem_dip=8, ink_rgb=(18,11,9), core_shadow_rgb=(196,122,95), core_shadow_band_px=10)
ours['nipple_to_hem_top_ink_px']=ours['hem_top_ink']-ours['nipple']
ours['nipple_to_fold_px']=ours['fold']-ours['nipple']
ours['exposed_below_hem_at_nipple_px']=ours['fold']-ours['hem_bot']
ours['exposed_fraction_of_nipple_to_fold']=round(ours['exposed_below_hem_at_nipple_px']/ours['nipple_to_fold_px'],2)
ours['hem_top_fraction_of_nipple_to_fold']=round(ours['nipple_to_hem_top_ink_px']/ours['nipple_to_fold_px'],2)
ours['nipple_height_above_fold_fraction']=round((ours['fold']-ours['nipple'])/(ours['fold']-ours['breast_top']),2)
ours['exposed_area_fraction_ellipse_model']=round(ellipse_frac_below(535,650,618),2)
out['ours_v16_front_for_comparison']=ours
json.dump(out,open(sys.argv[1],'w'),indent=1,default=lambda o: list(o) if isinstance(o,tuple) else o)
for k,v in out.items():
    print('==',k)
    for kk,vv in v.items(): print('  ',kk,vv)
