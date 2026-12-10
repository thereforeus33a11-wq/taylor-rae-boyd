import numpy as np, json, math
from PIL import Image
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
W=P+'fix17/chest_study/study_ours/work/'
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def med(a,box):
    x0,y0,x1,y1=box; return [int(round(v)) for v in np.median(a[y0:y1,x0:x1].reshape(-1,3),axis=0)]
prof={k:{int(y):x for y,x in v.items()} for k,v in json.load(open(W+'side_profiles.json')).items()}
HH=334.0; CROWN=89
res={'normalisers':dict(HH_px=HH, HH_how='crown 89 (top ink of the skull arc, ahoge excluded) to chin 423-424 (lowest chin skin, outer ink), own 4x check; fix16 MEASURE agrees (89/423)',
     herright_note='herright v14a is NOT an exact mirror of herleft v14: mirrored, its nipple sits ~6 px higher (570 vs 576) and its lower pole 4-5 px further forward (x 662 vs 666-668 at y 584-612); measured separately. Frames: herright measured after mirroring (u = 1663 - x) so both face image-left.')}
for side,bare,clo,nip in [('herleft','herleft_bare','herleft_clothed',(667,576)),('herright','herright_bare_mirrored','herright_clothed_mirrored',(667,570))]:
    pb=prof[bare]; pc=prof[clo]; r={}
    fa=P+('fix14/herleft/bare_v14.png' if side=='herleft' else 'fix14/herright/bare_v14a.png')
    fc=P+('fix14/herleft/clothed_v14.png' if side=='herleft' else 'fix14/herright/clothed_v14a.png')
    a=np.array(Image.open(fa).convert('RGB')).astype(float); c=np.array(Image.open(fc).convert('RGB')).astype(float)
    if side=='herright': a=a[:, ::-1]; c=c[:, ::-1]
    La=luma(a); Lc=luma(c)
    r['nipple']=list(nip); r['nipple_tip_x']=min(pb[y] for y in range(nip[1]-4,nip[1]+5))
    apx=min(pb[y] for y in range(555,640)); apy=[y for y in range(555,640) if pb[y]==apx]
    r['apex_most_forward']=[apx,[min(apy),max(apy)]]
    top=(727,530); r['breast_top_used']=list(top); r['breast_top_note']='soft: the upper contour is a near-straight ramp from the clavicle (y ~500) to the nipple; its slope (dx/dy) is -1.4..-1.8 above 530, steepest -2.2 at 530-540, then -1.2..-1.5; fix16 MEASURE read 530 +-4 (steepest 526, inflection 534). Range 500-535.'
    slopes={f'{y}-{y+10}':round((pb[y+10]-pb[y])/10,2) for y in range(500,580,10)}
    r['upper_contour_slope_dx_per_dy']=slopes
    fold=(677,645); r['fold_front']=list(fold)
    r['crown_to_nipple_HH']=round((nip[1]-CROWN)/HH,3); r['crown_to_fold_HH']=round((fold[1]-CROWN)/HH,3); r['crown_to_top_HH']=round((top[1]-CROWN)/HH,3)
    base=fold[1]-top[1]; r['breast_height_top_to_fold']=dict(px=base,HH=round(base/HH,3))
    r['nipple_to_fold']=dict(px=fold[1]-nip[1],HH=round((fold[1]-nip[1])/HH,3))
    r['top_to_nipple']=nip[1]-top[1]
    r['nipple_height_above_fold_fraction']=round((fold[1]-nip[1])/base,2); r['upper_pole_fraction']=round((nip[1]-top[1])/base,2)
    # projection vs chord top->fold, at the apex row and at the nipple row
    def chord_x(y): return top[0]+(fold[0]-top[0])*(y-top[1])/(fold[1]-top[1])
    r['projection_horizontal_from_top_fold_chord_at_nipple_row']=round(chord_x(nip[1])-pb[nip[1]],1)
    best=max(range(top[1],fold[1]),key=lambda y:chord_x(y)-pb[y]); r['projection_max_from_chord']=[round(chord_x(best)-pb[best],1),best]
    below=min(pb[y] for y in range(650,661)); belly=min(pb[y] for y in range(700,881)); bellyy=[y for y in range(700,881) if pb[y]==belly]
    r['torso_contour_x_just_below_fold_650_660']=[min(pb[y] for y in range(650,661)),max(pb[y] for y in range(650,661))]
    r['projection_beyond_ribs_below_fold']=below-apx
    r['belly_front_min_x']=[belly,[min(bellyy),max(bellyy)]]; r['projection_beyond_belly_line']=belly-apx
    r['lower_pole_tuck_apex_to_fold']=dict(dx=fold[0]-apx, dy=fold[1]-nip[1])
    r['lower_contour_x_offset_from_apex_10pct_steps']=[pb[int(round(nip[1]+(fold[1]-nip[1])*t/10))]-apx for t in range(11)]
    ang=math.degrees(math.atan2(top[0]-pb[nip[1]], nip[1]-top[1])); r['upper_slope_angle_from_vertical_deg']=round(ang,1)
    # fold line going back along the side (darkest pixel per column)
    fl=[]
    for x in range(fold[0]+2,800,4):
        seg=La[620:660,x]; i=int(np.argmin(seg))
        if seg[i]<110: fl.append([x,620+i,int(seg[i])])
    r['fold_line_back_trace_x_y_L']=fl
    # clothed: hem
    R,G,B=c[...,0],c[...,1],c[...,2]; red=(R>95)&(R>2.5*G)&(B<75)
    hem={}
    for x in range(650,830):
        idx=np.where(red[585:700,x])[0]
        if len(idx)<3: continue
        runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1); run=max(runs,key=len)
        t,b=run[0]+585,run[-1]+585; y=t-1
        while Lc[y,x]<150 and y>t-6: y-=1
        tt=y+1; y=b+1
        while Lc[y,x]<150 and y<b+6: y+=1
        hem[x]=(tt,y-1)
    xs=sorted(hem); fx=[x for x in xs if x<=680]
    r['hem_front_columns_top_bot']={str(x):hem[x] for x in xs if x<=690}
    ft=min(hem[x][0] for x in fx); fb=max(hem[x][1] for x in fx if x>=664)
    r['hem_top_at_front']=ft; r['hem_bot_at_front_x664_680']=fb
    r['nipple_to_hem_top']=ft-nip[1]; r['nipple_to_hem_bot']=fb-nip[1]
    r['hem_band']=[min(hem[x][1]-hem[x][0] for x in xs if 670<x<820), max(hem[x][1]-hem[x][0] for x in xs if 670<x<820)]
    r['hem_slope_back_px_per_px']=round((hem[818][0]-hem[674][0])/(818-674),3) if 818 in hem and 674 in hem else None
    tipx=min(pc[y] for y in range(595,616)); tipy=[y for y in range(595,616) if pc[y]==tipx]
    r['hem_tip_front_x']=[tipx,[min(tipy),max(tipy)]]
    r['hem_tip_vs_bare_apex_px_positive_is_in_front']=apx-tipx
    r['shirt_contour_minus_bare_contour_by_row']={str(y):pb[y]-pc[y] for y in range(560,616,5)}
    r['exposed_below_hem_at_front']=fold[1]-fb
    r['exposed_fraction_of_nipple_to_fold']=round((fold[1]-fb)/(fold[1]-nip[1]),2)
    r['hem_top_fraction_of_nipple_to_fold']=round((ft-nip[1])/(fold[1]-nip[1]),2)
    r['tuck_from_hem_bottom_to_fold']=dict(dx=fold[0]-pb[fb], dy=fold[1]-fb)
    # pale strip under the hem (clothed), rows with luma > 200 directly under hem bottom
    ps={}
    for x in [698,706,714,722,730,746,770,786]:
        if x not in hem: continue
        y=hem[x][1]+1; n=0
        while Lc[y+n,x]>195: n+=1
        ps[str(x)]=n
    r['pale_strip_rows_luma_gt195']=ps
    r['colours']=dict(pale_strip=med(c,(700,hem[706][1]+2,712,hem[706][1]+7)), underboob_front=med(c,(680,622,690,632)), core_shadow=med(c,(700,632,712,640)),
                      fold_ink=[int(v) for v in a[645,700]], bare_upper_breast=med(a,(690,560,700,575)), bare_lower_pole=med(a,(675,600,685,615)))
    res[side]=r
json.dump(res,open(W+"computed_side.json","w"),indent=1,default=lambda o:o.item() if hasattr(o,"item") else str(o))
for s in ('herleft','herright'):
    print('==',s)
    for k,v in res[s].items():
        if k in ('fold_line_back_trace_x_y_L','hem_front_columns_top_bot'): print(' ',k, str(v)[:300]); continue
        print(' ',k,v)
