# Consolidate head-roll / turn / gaze / neck / back / piercing / chest numbers into measure.json.
import json, math, numpy as np, sys
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v3/raw'; OUT=sys.argv[1]
lm=json.load(open(W+'/lm_landmarks.json')); jo=json.load(open(W+'/j_outline.json')); tee=json.load(open(W+'/tee.json'))
def ang(p,q):  # angle of line p->q (q to image-right); + = image-right end HIGHER (rises to image-right)
    return math.degrees(math.atan2(-(q[1]-p[1]), q[0]-p[0]))
r=lambda v,n=2: round(float(v),n)
eR=lm['hisR']; eL=lm['hisL']
irisR=(eR['iris_circle']['cx'],eR['iris_circle']['cy']); irisL=(eL['iris_circle']['cx'],eL['iris_circle']['cy'])
pupR=(eR['pupil']['cx'],eR['pupil']['cy']); pupL=(eL['pupil']['cx'],eL['pupil']['cy'])
outR=(738,378.5); innR=(802.5,380.0); innL=(869,373.5); outL=(933,358.5)
midR=((outR[0]+innR[0])/2,(outR[1]+innR[1])/2); midL=((outL[0]+innL[0])/2,(outL[1]+innL[1])/2)
browR=(774.3,333.4); browL=(900.5,320.7)
bites=sorted([(b['cx'],b['cy']) for b in lm['bites'] if b['cy']<480],key=lambda p:p[0])
lipL=tuple(lm['lips']['left']); lipR=tuple(lm['lips']['right'])
hoop9=(732,449); hoop7=(960,429)
roll={
 'pupil_line_iris_circle_centres':r(ang(irisR,irisL)),
 'pupil_line_dark_pupil_centroids':r(ang(pupR,pupL)),
 'eye_corner_line_outer':r(ang(outR,outL)),
 'eye_corner_line_inner':r(ang(innR,innL)),
 'eye_opening_midpoints':r(ang(midR,midL)),
 'brow_pair_centroids':r(ang(browR,browL)),
 'lobe_hoops':r(ang(hoop9,hoop7)),
 'vampire_bites':r(ang(bites[0],bites[1])),
 'mouth_corners':r(ang(lipL,lipR)),
 'jaw_V_mirror_axis_y440_500':5.2,'jaw_V_mirror_axis_y455_500':5.5,
 'cheek_outline_mirror_axis_y404_440':-0.6,
}
core=[roll[k] for k in ['pupil_line_iris_circle_centres','eye_corner_line_outer','eye_corner_line_inner','eye_opening_midpoints','brow_pair_centroids','lobe_hoops','vampire_bites','jaw_V_mirror_axis_y440_500','jaw_V_mirror_axis_y455_500']]
best=float(np.median(core))
# midline axis (nose glint, septum, lip centre, bites mid, chin)
mid_pts=[(834.4,413.6),(838.1,430.5),(lm['lips']['cx'],lm['lips']['cy']),((bites[0][0]+bites[1][0])/2,(bites[0][1]+bites[1][1])/2),(843.0,501.0)]
P=np.array(mid_pts); c=np.polyfit(P[:,1],P[:,0],1); nmc=math.degrees(math.atan(c[0]))
eyemid=((irisR[0]+irisL[0])/2,(irisR[1]+irisL[1])/2)
roll['nose_mouth_chin_line_fit']=r(nmc); roll['eye_midpoint_to_chin']=r(math.degrees(math.atan((843.0-eyemid[0])/(501-eyemid[1]))))
# jaw axis model: vertical-ish line through (843.5,450) tilted 5.3 deg (lower end to image-right)
ax=lambda y: 843.5+math.tan(math.radians(5.3))*(y-450)
turn={'axis':'jaw V mirror axis: x(y)=843.5+0.0928*(y-450)',
 'offsets_px_from_axis_(+ = image-right)':{
   'eye_midpoint(iris)':r(eyemid[0]-ax(eyemid[1]),1),'nose_glint':r(834.4-ax(413.6),1),'septum_centre':r(838.1-ax(430.5),1),
   'lip_centre':r(lm['lips']['cx']-ax(lm['lips']['cy']),1),'bites_mid':r(mid_pts[3][0]-ax(mid_pts[3][1]),1),'chin_tip':r(843.0-ax(501),1)},
 'cheek_halfwidths_at_y412_from_axis':{'image_left_his_right':r(ax(412)-740,1),'image_right_his_left':r(942-ax(412),1)},
 'cheek_widths_at_y412_from_nose_glint_x':{'image_left':r(834.4-740,1),'image_right':r(942-834.4,1)},
 'ears':{'image_left_his_right':'outer edge about x 685-688 (y 410-420, includes white wisps); top third hidden by hair, visible y about 380-460; about 155 px from the axis',
         'image_right_his_left':'fully visible, top (984,339), outer edge about x 993-1003 (y 370-400), lobe hoop bottom about y 440; about 166 px from the axis'},
 'lower_face_midline':'nose glint, septum, lips, bites and chin tip lie on one line parallel to the roll (5.1 deg) that sits 3-6 px (mean 4.6) left of the jaw-side axis and 6-7 px left of the eye midpoint',
 'estimate_deg':2.5,'estimate_range_deg':[1.5,3.5],'direction':'toward his right (image-left)','estimate':'the outline itself is not turned; the lower-face features are drawn 4-6 px off-centre to image-left, which reads as a turn of about 2-3 deg toward his right; the ear spread (his left ear about 11 px further out) agrees in direction, size uncertain (hair over his right ear)'}
# gaze
def frac(o,i,p):
    v=np.subtract(i,o); w=np.subtract(p,o); t=float(np.dot(w,v)/np.dot(v,v)); L=float(np.linalg.norm(v)); return t,L
tR,LR=frac(outR,innR,irisR); tL,LL=frac(outL,innL,irisL)
nasalR=(tR-0.5)*LR; nasalL=(tL-0.5)*LL
gaze={'his_right_eye(image-left)':dict(opening_outer=outR,opening_inner=innR,iris_centre=[r(irisR[0],1),r(irisR[1],1)],iris_r=r(eR['iris_circle']['r'],1),
        fraction_from_outer=r(tR,3),nasal_offset_px=r(nasalR,1),row379_white_outer_px=24,row379_white_inner_px=14),
      'his_left_eye(image-right)':dict(opening_inner=innL,opening_outer=outL,iris_centre=[r(irisL[0],1),r(irisL[1],1)],iris_r=r(eL['iris_circle']['r'],1),
        fraction_from_outer=r(tL,3),nasal_offset_px=r(nasalL,1)),
      'conjugate_shift_px_toward_image_right':r((nasalR-nasalL)/2,1),'vergence_px_each_eye_nasal':r((nasalR+nasalL)/2,1),
      'read':'looks at the viewer; slight convergence (canon); the eyes are turned about 2 px (about 4 deg) toward his left, which about cancels the 2-3 deg head turn toward his right'}
# transforms
def T_front(p,th=best,c=(846.0,500.0)):
    t=math.radians(th); x,y=p[0]-c[0],p[1]-c[1]
    return [r(c[0]+x*math.cos(t)-y*math.sin(t),1), r(c[1]+x*math.sin(t)+y*math.cos(t),1)]
def T_back(p,th=11.0,c=(818.0,466.0)):
    t=math.radians(th); x,y=p[0]-c[0],p[1]-c[1]
    return [r(c[0]+x*math.cos(t)+y*math.sin(t),1), r(c[1]-x*math.sin(t)+y*math.cos(t),1)]
pieces={'1 septum':(838.4,430.1),'2 brow ball top':(920.7,312.6),'2 brow ball bottom':(920.7,326.2),'3 bite his R':(823.7,472.3),'4 bite his L':(857.2,469.4),
 '5 helix ball':(1001.4,360.4),'6 mid-helix hoop':(996,387),'7 lobe hoop his L':(960,429),'8 rim hoop his R':(693,412),'9 lobe hoop his R':(732,449)}
lmk={'iris his R':irisR,'iris his L':irisL,'chin tip':(843,501),'hair top':(885,71),'hair widest row centre (y260)':(841.5,260),'hair widest left (621,260)':(621,260),'hair widest right (1062,260)':(1062,260),
     'strand at y380':(952.5,380),'strand at y340':(958,340),'nape tips his R (775,512)':(775,512),'nape tips his L (918,494)':(918,494),
     'jaw/neck junction left':(805,497),'jaw/neck junction right':(893,490),'jaw axis at y450':(843.5,450)}
th=best; c=(846.0,500.0); t=math.radians(th)
A=[[math.cos(t),-math.sin(t),c[0]-c[0]*math.cos(t)+c[1]*math.sin(t)],[math.sin(t),math.cos(t),c[1]-c[0]*math.sin(t)-c[1]*math.cos(t)]]
tb=math.radians(11.0); cb=(818.0,466.0)
Ab=[[math.cos(tb),math.sin(tb),cb[0]-cb[0]*math.cos(tb)-cb[1]*math.sin(tb)],[-math.sin(tb),math.cos(tb),cb[1]+cb[0]*math.sin(tb)-cb[1]*math.cos(tb)]]
neck=json.load(open(W+'/neck.json'))
res={
 'image_front':'fly_closed/final/clothed_front.png','image_back':'fly_closed/final/clothed_back.png',
 'conventions':'pixels of the 1664x2496 images, x right, y down; roll angles in degrees, + = the image-right side is higher (his left side higher = head rolled toward his right shoulder)',
 'front':{
  'roll_deg':roll,'roll_best_deg':r(best),'roll_best_range':[5.2,5.9],
  'roll_notes':'every rigid head feature agrees within about +-0.4 deg; the mouth line is flatter (4.0) and is being redesigned elsewhere; the upper cheek outline is drawn nearly upright (-0.6, rms 2.4 px, poor fit) while the jaw V gives 5.2-5.5 (rms 1.1-1.2 px, good fit); a free ellipse fit to the partial outline is unstable (13.8 deg) and is not used',
  'landmarks':{'iris_circle_his_R':[r(irisR[0],1),r(irisR[1],1)],'iris_circle_his_L':[r(irisL[0],1),r(irisL[1],1)],'pupil_dark_centroid_his_R':[r(pupR[0],1),r(pupR[1],1)],'pupil_dark_centroid_his_L':[r(pupL[0],1),r(pupL[1],1)],
     'eye_corners':{'his_R_outer':outR,'his_R_inner':innR,'his_L_inner':innL,'his_L_outer':outL},'brow_his_R_fragment_centroid':browR,'brow_his_L_mirror_span_centre':browL,
     'brow_his_L_slopes_deg':{'inner_part_x859_905':18.0,'tail_x908_925':-2.2,'whole':12.7},'nose_glint':(834.4,413.6),'septum_ring_circle':(838.1,430.5,11.4),'lip_corners':[lipL,lipR],'lip_centroid':[r(lm['lips']['cx'],1),r(lm['lips']['cy'],1)],
     'bites':[[r(b[0],1),r(b[1],1)] for b in bites],'chin_tip':(843,501),'face_width_rows':{'412':[740,942],'436':[745,931],'452':[755,919],'468':[771,901],'484':[799,884],'492':[816,873]}},
  'turn_yaw':turn,'gaze':gaze,
  'neck_choker_shoulders':{
     'choker':{'x_ends':[800,898],'centre_x':849.0,'top_y_ends':[505.6,504.0],'bottom_y_ends':[532.8,530.2],'centre_top_bottom':[519,539],'dip_vertex_x':846.4,'height_px':21,
        'slope_deg_top':1.0,'slope_deg_bottom':1.7,'note':'image-right end 2-3 px higher; it dips about 13 px at the centre front; essentially level'},
     'neck_sides_above_choker':{'image_left_x':'about 802-805, vertical over y 490-508','image_right_x':'about 893-897, near vertical over y 485-505','centre_x':849,'tilt_deg':'0-2 (not measurably tilted)'},
     'neck_strip_chin_to_choker_px':'about 4 px at the chin tip (jaw line y 501-505, choker top 519 at the centre), 8-13 px under the jaw sides',
     'shoulder_tops':{'image_left_x680_700_y':552,'image_right_x960_1000_y':'550-551','slope_deg':0.3,'level':True},
     'body_midline_x':{'shoulders_y560':840.5,'shoulders_y600':840.0,'waist_y900':837.5,'soles_y2450':836.5},
     'head_vs_neck':'the face (jaw axis 843-848 at the chin) sits about 4-6 px left of the neck/choker centre (849); the skull top centre is about 20 px left of the body midline because of the roll',
     'pivot':{'xy':[846.0,500.0],'why':'the chin/neck junction on the jaw axis: the choker, neck sides and chin tip stay put; the jaw meets the neck about 4 px higher on the image-left side and about 5 px lower on the image-right side after the rotation, which needs a small neck-strip patch'}},
  'levelling_transform':{'angle_deg':r(best),'direction':'clockwise on screen (image-right side goes down)','pivot':[846.0,500.0],'affine_2x3_maps_old_to_new':[[r(v,6) for v in row] for row in A],
     'piece_centres_after':{k:{'before':list(v),'after':T_front(v)} for k,v in pieces.items()},
     'landmarks_after':{k:{'before':list(v),'after':T_front(v)} for k,v in lmk.items()},
     'expected_after':'eye line 0 +-0.4 deg; jaw axis vertical through x about 848 (neck centre 849); crown spike moves about 42 px right; hair widest row centre moves about 23 px right (to about 865); his-right nape tips rise about 7 px, his-left nape tips drop about 7 px (now about level)'},
  'chest_tee':{
     'panel_px_x690_1002':67362,'tee_px_incl_sleeves':tee['tee_px'],
     'neckline_top_y_by_x':{'690':628,'710':615,'730':595,'750':585,'770':585,'790':592,'810':608,'830':618,'850':627,'870':633,'890':637,'910':640,'930':643,'950':647,'970':651,'990':655},
     'hem_bottom_y_by_x':{'720':860,'740':836,'760':831,'780':840,'800':833,'820':833,'840':835,'860':838,'880':842,'900':854,'920':851,'940':862,'960':873},
     'chest_side_edges_below_sleeves':{'790':[697,983],'800':[698,978],'810':[707,972],'820':[709,969]},
     'print_bbox':[729,671,967,790],'print_px':6127,'print_L_mean':93,
     'fabric_L':{'mean':24.7,'by_band':{'y640_680':{'his_R':21.2,'mid':21.0,'his_L':21.8},'y690_740':{'his_R':28.6,'mid':27.8,'his_L':29.6},'y745_775':{'his_R':27.4,'mid':27.4,'his_L':26.7},'y785_815':{'his_R':15.6,'mid':19.6,'his_L':16.6},'y815_835':{'his_R':15.4,'mid':20.0,'his_L':14.8}}},
     'fabric_L_column_profiles_sigma8_y640_830_step10':{'x770':[18.5,20.3,21.9,23.3,24.3,24.2,25.0,28.8,33.3,35.0,35.3,34.4,30.5,25.5,21.7,18.7,17.5,17.8,18.7,19.0],'x842':[20.1,20.3,20.7,21.1,21.5,23.2,25.1,26.0,27.3,29.8,29.0,27.8,27.1,24.7,22.3,21.1,19.9,19.4,20.1,20.8],'x915':[20.5,21.2,22.3,23.6,25.7,27.5,28.8,31.6,32.6,32.1,30.4,29.4,28.4,26.3,23.4,19.8,17.5,16.9,17.2,16.8]},
     'reading':'the brighter band at y 700-770 is mostly the plum haze of the print, not form light (it is as bright at the sternum as on the pecs); the pec cue itself is about +3-5 levels per lobe over the sternum and an under-pec drop of about 4 levels against the sternum, so from the front the chest reads flat'}},
 'back':{
  'roll_deg':{'lobe_hoops_(723,376)-(940,417)':r(ang((723,376),(940,417))),'ear_tops_(715,295)-(975,351)':r(ang((715,295),(975,351))),'mid_ear_(337)-(385)':r(ang((715,337),(975,385))),'nape_tips_line':-10.0},
  'roll_note':'in the back view image-right is his right; image-right ear about 41-56 px lower, so the head is rolled toward his right shoulder (same sense as the front) by about 11 deg, about twice the front',
  'roll_best_deg':-11.0,
  'head_vs_neck':{'choker_x_ends':[763,872],'choker_centre_x':817.5,'choker_top_ends_y':[476.8,478.6],'choker_slope_deg':-1.1,'ear_midpoint_x':846,'head_centre_rows_x':'850-873 over y 137-407','body_midline_x':{'y560':821,'waist_y900':824,'soles':827.5},
     'note':'the head sits about 30-45 px right of the neck because of the roll'},
  'shoulder_tops':{'image_left_x660':536,'image_right_x990':531,'slope_deg':0.9},
  'strand':{'path':'x 724 at y 399 to 720 at y 497 (white), crimson from y 507, curls out to (700,554) on the shoulder','lean_deg_y380_530':-4.1},
  'pivot':[818.0,466.0],'levelling_transform':{'angle_deg':11.0,'direction':'counter-clockwise on screen (image-right side goes up)','affine_2x3_maps_old_to_new':[[r(v,6) for v in row] for row in Ab],
     'landmarks_after':{k:{'before':list(v),'after':T_back(v)} for k,v in {'lobe hoop his L (723,376)':(723,376),'lobe hoop his R (940,417)':(940,417),'ear top his L':(715,295),'ear top his R':(975,351),'ear midpoint':(846,360),'hair top spike':(845,67),'strand at y390':(724,390)}.items()}},
  'consistency_flag':'the back choker sits at y 468-499 and the front choker at y 503-539 (35-40 px higher in the back), back shoulder tops are about 18 px higher than the front; not part of this job but visible side by side'},
 'piercings':{'recipe_inputs':['input image (here fly_closed front)','src_model/<tag>_<group>.png model redraws of 4x canon crops + in_<group>.png + cached warp_<tag>_<group>.json (affine onto the canon grid)','tools/views/front.json (groups, ROIs, guard boxes, stud centres, sizes)','balls.py procedural studs (centre, d, old_r, protect)','no model call and no spend for the front'],
   'front_groups_identical_to_recipe_inputs':{'mouth2':True,'left2':True,'right2':True,'navel2':'636 px differ at y>=1010 (closed waistband), 0 px inside piece box 10'},
   'runs_on_unlevelled_fly_closed_front':True,
   'back':'fly_closed back md5 98c11659... equals the back the recipe was tested on; make_view.py --cfg clothed_back_test.json runs on it unlevelled with src_views/back o1_ears (no model call); after levelling the 5 ear pieces move like the head',
   'path_cautions':'pass --in and --out every time: the configs default to inputs in turnaround/final/ (off limits) and outputs in piercing_detail/; measure.py, transplant.py and check.py section A/B read him_front_Apose.png, so use v3 copies with those reads removed',
   'runs_on_levelled_front_as_is':False,
   'why_not':'the warps, ROIs, guard boxes and stud centres are fixed canon coordinates; after levelling every head piece moves 1-17 px (see levelling_transform.piece_centres_after); the navel piece does not move',
   'route':'run make_view.py --cfg front.json --in fly_closed front (copy to v3/tools first) BEFORE levelling, level the head with the finished pieces riding in the head layer at 4x, then re-stamp the four black beads procedurally at the transformed centres (crisp, glint stays at 10-11 o-clock in picture space); or compose the head rotation into each warp_<tag>_<group> and transform ROIs/boxes so the silver pieces come straight from the 8x model layer onto the levelled grid (one resample)',
   'transplant_route':'needs him_front_Apose.png and final_proto/front_detailed.png as base/front; both are open-fly originals that this job may not open, so do not use transplant.py here'},
 'chest_sides':{'his_left_bow_perp_px':21.92,'his_left_fullest_y':693,'his_left_chord':[[768,600],[662,835]],'his_right_bow_perp_px':21.83,'his_right_fullest_y':666,'his_right_chord':[[890,575],[985,812]],
   'flat_canon_bow':[9.36,8.11],'old_bust_bow':[71.66,71.94],'added_over_flat_px':[12.6,13.7],
   'fullest_at_fraction_of_tee_height':[0.396,0.384],'front_equivalent_fullest_y':'about 700-705 (neckline 618 + 0.39 x 217)','tuck':'falls to 7 px by 0.77 of the tee height = front y about 784, the pec line',
   'fly_closed_sides_vs_chest_swell_sides':'0 px changed in the chest boxes; the bow numbers hold'}
}
json.dump(res,open(OUT,'w'),indent=1,default=list)
print('best front roll',best); print(json.dumps(res['front']['levelling_transform']['piece_centres_after'],indent=0)); print(json.dumps(res['front']['turn_yaw']['offsets_px_from_axis_(+ = image-right)'])); print(res['front']['roll_deg']); print(res['front']['gaze']); print(json.dumps(res['front']['levelling_transform']['landmarks_after'])); print(res['back']['roll_deg']); print(json.dumps(res['back']['levelling_transform']['landmarks_after']))
