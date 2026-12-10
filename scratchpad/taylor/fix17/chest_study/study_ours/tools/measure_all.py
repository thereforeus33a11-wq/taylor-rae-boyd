"""All numbers for study_ours. Run after measure_front.py and side_profile.py (writes work/*.json).
Writes work/computed.json."""
import numpy as np, json, math
from PIL import Image
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
W=P+'fix17/chest_study/study_ours/work/'
FR={'v14_clothed':'fix14/front/clothed_v14.png','v14_bare':'fix14/front/bare_v14.png',
    'v16_clothed':'fix16/chest/clothed_v16chest_shade0.png','v16_bare':'fix16/chest/bare_v16chest.png'}
def load(f): return np.array(Image.open(P+f).convert('RGB')).astype(float)
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def med(a,box):
    x0,y0,x1,y1=box; return [int(round(v)) for v in np.median(a[y0:y1,x0:x1].reshape(-1,3),axis=0)]
T=json.load(open(W+'front_traces.json'))
HH=331.0; NS=182.0; NX=709; NY=579; MID=800
SHOULDER=483.0  # outer deltoid to outer deltoid at y 500 (56 px below the shoulder top), bare v14
CHEST_AT_NIPPLE=324.0; RIB_AT_FOLD=336.0
out={'normalisers':dict(HH_px=HH,HH_how='crown 79 (top ink of the skull arc, ahoge excluded) to chin 410 +-4 (fix16 MEASURE; own eye check of the chin skin bottom 405-410). Canonical 1 HH = 333 px; @333 = raw x 1.006, i.e. raw within 1 px.',
     NS_px=NS, NS_how='nipple centres (709,579) and (891,579), front is mirror-symmetric about x 800',
     shoulder_px=SHOULDER, shoulder_how='bare v14, outer contour of the arms at y 500 (x 559 and 1042); 486-490 at y 510-530; arms angle outward below y 540 so lower rows are not used',
     chest_width_at_nipple_px=CHEST_AT_NIPPLE, chest_how='outer edges of the torso contour ink at y 580 (x 638 and 962)',
     rib_width_at_fold_px=RIB_AT_FOLD, rib_how='torso contour outer edges at y 650 (x 632 and 968)')}
def norm(v):
    return dict(px=v, HH=round(v/HH,3), NS=round(v/NS,3), SW=round(v/SHOULDER,3), at333=round(v*333/HH,1))
front={}
for k,f in FR.items():
    a=load(f); L=luma(a)
    u={int(x):v for x,v in T[k]['under'].items()}
    r={}
    if 'hem' in T[k]:
        h={int(x):v for x,v in T[k]['hem'].items()}
        top=lambda x:h[x]['top']; bot=lambda x:h[x]['bot']
        r['hem_top_at_nipple_y']=top(NX); r['hem_bot_at_nipple_y']=bot(NX)
        r['nipple_to_hem_top']=norm(top(NX)-NY); r['nipple_to_hem_bot']=norm(bot(NX)-NY)
        r['hem_band_top_to_bottom_edge']=bot(NX)-top(NX); r['hem_red_rows_at_nipple']=h[NX]['red_rows']
        band=[bot(x)-top(x) for x in range(690,800)]; r['hem_band_range_690_800']=[min(band),max(band)]
        tops={x:top(x) for x in range(675,801)}
        pk=min(tops.values()); pkx=[x for x,v in tops.items() if v==pk]
        r['hem_peak_top_y']=pk; r['hem_peak_x_range']=[min(pkx),max(pkx)]
        r['hem_peak_offset_medial_of_nipple']=[min(pkx)-NX,max(pkx)-NX]
        r['hem_centre_top_y']=top(MID); r['hem_centre_bot_y']=bot(MID)
        r['hem_centre_dip_below_peak']=top(MID)-pk; r['hem_centre_vs_nipple_column']=top(MID)-top(NX)
        r['hem_fall_30px_lateral']=top(NX-30)-top(NX); r['hem_fall_40px_lateral']=top(NX-40)-top(NX)
        r['hem_top_profile_x_y']=[[x,top(x)] for x in range(645,801,5)]
        r['hem_bot_profile_x_y']=[[x,bot(x)] for x in range(645,801,5)]
    # under-curve run around the nipple column, her right breast
    thr=125
    x=NX
    while x+1 in u and u[x+1]['L']<thr and x+1<MID: x+=1
    xm=x
    x=NX
    while x-1 in u and u[x-1]['L']<thr and x-1>640: x-=1
    xl=x
    ys={xx:u[xx]['y'] for xx in range(xl,xm+1)}
    low=max(ys.values()); lowx=[xx for xx,v in ys.items() if v==low]
    deep=float(np.mean(lowx))
    flat2=[xx for xx,v in ys.items() if v>=low-2]
    if 'hem' in T[k]:
        # lateral junction: first x (from lateral side) where the under-curve leaves the hem bottom by >=3 px
        lat=None
        for xx in range(xl,NX):
            if xx in h and ys[xx]-h[xx]['bot']>=3: lat=xx-1; break
        laty=h[lat]['bot']
        r['medial_end_to_hem_bottom_gap']=ys[xm]-h[xm]['bot']
        r['medial_end_hem_bottom_y']=h[xm]['bot']
    else:
        # bare: lateral edge = outermost outline x (row scan) between y 560 and 640
        lat=None; laty=None
        for yy in range(560,645):
            row=L[yy,645:700]; d=np.where(row<90)[0]
            if len(d) and (lat is None or d[0]+645<lat): lat=int(d[0]+645); laty=yy
    r['undercurve_lateral_end']=[lat,laty]; r['undercurve_medial_end']=[xm,ys[xm]]
    r['undercurve_lowest_y']=low; r['undercurve_lowest_x_range']=[min(lowx),max(lowx)]
    r['deepest_x']=deep; r['deepest_minus_nipple_x_medial_positive']=round(deep-NX,1)
    r['nipple_to_fold']=norm(low-NY)
    chord=xm-lat
    r['chord_lateral_to_medial']=norm(chord)
    r['nipple_to_medial_end']=norm(xm-NX); r['nipple_to_lateral_end']=norm(NX-lat)
    r['medial_end_from_midline']=MID-xm; r['gap_between_medial_ends']=norm(2*(MID-xm))
    cy=laty+(ys[xm]-laty)*(deep-lat)/chord
    r['depth_below_chord']=round(low-cy,1); r['depth_over_half_chord']=round((low-cy)/(chord/2),2)
    r['lowest_point_along_chord_from_medial_end_pct']=round(100*(xm-deep)/chord)
    r['flat_bottom_within_2px_x']=[min(flat2),max(flat2)]; r['flat_bottom_fraction_of_chord']=round((max(flat2)-min(flat2)+1)/chord,2)
    # medial rise angle over the last 10 px of ink
    x10=xm-10; r['medial_rise_angle_deg_last10px']=round(math.degrees(math.atan2(ys[x10]-ys[xm],10)),0)
    if 'hem' in T[k]:
        x10=lat+10; r['lateral_rise_angle_deg_first10px']=round(math.degrees(math.atan2(ys[x10]-laty,10)),0)
        r['exposed_below_hem_at_nipple']=norm(low-h[NX]['bot']) if False else norm(ys.get(NX,low)-h[NX]['bot'])
        r['exposed_at_lowest_point']=norm(low-h[int(round(deep))]['bot'])
        r['hem_top_fraction_of_nipple_to_fold']=round((h[NX]['top']-NY)/(low-NY),2)
        r['hem_bot_fraction_of_nipple_to_fold']=round((h[NX]['bot']-NY)/(low-NY),2)
        r['exposed_fraction_of_nipple_to_fold']=round((ys.get(NX,low)-h[NX]['bot'])/(low-NY),2)
    r['undercurve_trace_x_y']=[[xx,ys[xx]] for xx in range(xl,xm+1,3)]
    # ink widths (vertical FWHM) on the under-curve
    def fwhm(x,y,half=6):
        col=L[y-half:y+half+1,x]; mn=col.min(); bg=np.median(np.r_[col[:3],col[-3:]]); return int((col<(mn+bg)/2).sum()), int(mn)
    r['undercurve_ink_fwhm_px']={str(xx):fwhm(xx,ys[xx]) for xx in [NX, NX+27, NX+50] if xx in ys}
    r['undercurve_ink_rgb_darkest']={str(xx):u[xx]['rgb'] for xx in [NX, NX+27, NX+50] if xx in u}
    # mirror check
    xr=891
    while xr-1 in u and u[xr-1]['L']<thr and xr-1>MID: xr-=1
    r['mirror_check_her_left_medial_end_x']=xr; r['mirror_of_her_right_medial_end']=1600-xm
    # colours
    c={}
    if 'clothed' in k:
        hb=h[NX]['bot']
        c['shirt_lit']=med(a,(695,555,725,592)); c['hem_lit']=med(a,(720,h[720]['red_top']+1,740,h[720]['red_top']+5))
        c['hem_shadow_side']=med(a,(650,h[650]['red_top']+1,656,h[650]['red_top']+5))
        c['pale_strip_nipple_col']=med(a,(700,hb+2,718,hb+7)); c['pale_strip_medial_x770_790']=med(a,(770,h[780]['bot']+2,790,h[780]['bot']+6))
        c['shirt_side_wedge']=med(a,(645,596,652,620))
    else:
        c['bare_upper_mound_pale']=med(a,(690,590,700,605)); c['bare_lateral_mound']=med(a,(662,590,670,610))
        c['areola']=med(a,(705,575,713,583))
    c['underboob_mid']=med(a,(700,low-20,718,low-13)); c['core_band']=med(a,(700,low-6,718,low-2))
    c['crease_ink']=u[NX]['rgb'] if NX in u else None
    c['rib_below_crease']=med(a,(700,low+5,718,low+12)); c['sternum_gap_below_hem']=med(a,(794,640,806,650))
    r['colours']=c
    # tone sequence down the nipple column (her right)
    seq=[]; prev=None
    for yy in range(NY+10,low+14):
        seq.append([yy]+[int(v) for v in a[yy,NX]])
    r['nipple_column_rgb_589_to_fold+13']=seq
    front[k]=r
out['front']=front
# logo, neckline
out['front_context']=dict(neck_V_trim_at_x800=[529,542], neck_V_bottom_to_nipple_line=norm(579-542),
    logo_bbox_letters='x 845-913, y 540-587 (fix16 MEASURE); DELIVERY letters reach y 583 at x 891',
    logo_bottom_minus_nipple_y=[583-579,587-579], her_left_nipple_inside_logo=True,
    torso_contour_ink_fwhm_px=3, silhouette_ink_rgb=[18,11,9])
json.dump(out,open(W+'computed_front.json','w'),indent=1)
for k,r in front.items():
    print('==',k)
    for kk,v in r.items():
        if kk in ('hem_top_profile_x_y','hem_bot_profile_x_y','undercurve_trace_x_y','nipple_column_rgb_589_to_fold+13'): continue
        print(' ',kk,v)
