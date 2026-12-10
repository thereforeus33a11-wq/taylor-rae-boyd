import json, sys
c=json.load(open('work/computed.json'))
m={}
m['meta']=dict(
 study='near-front originals: chest, crop hem, K5 bumps, underboob',
 panels={
  'A':dict(id='58a6821a',duplicates_md5_identical=['bb4be775','c59e6b45'],size=[1584,1225],
           chest_crop_box=[560,430,960,620],pose='seated, leaning back on her left arm, right hand on head; torso yaw ~10-20 deg to image-left (her right); camera slightly below; chest roll 1-7 deg (her left side up); torso twisted (neck V to navel 18 deg)',
           near_breast='her left (image right)'),
  'B':dict(id='6df88b20',part='main bike panel',size=[1099,1501],chest_crop_box=[470,455,760,580],
           pose='riding upright; torso centre line vertical (0.6 deg); yaw ~10-20 deg to image-left; her left arm forward to the grip lifts the near breast/shoulder (shoulders 7.6 deg, eye line 5.5 deg)',
           near_breast='her left (image right)'),
  'S':dict(id='6df88b20',part='top strip panel (y 0-128), chest close-up',chest_crop_box=[590,0,965,130],
           pose='close to frontal; hem centre dip midway between the nipples; roll ~3 deg (image right lower); camera slightly below; no head visible; left nipple hidden by hair (x estimated 630 +-6)')},
 coordinates='raw pixel coordinates of each original upload, x right, y down',
 normalisers=dict(
  HH='crown (outer hair edge over the skull, no ahoge) to chin (bottom of chin skin), G1 rules. A: along the head axis (eye midpoint -> chin, 29 deg), 335 px (335-350 from eye-chin x 1/0.42). B: crown 76 (hair touches the upper panel edge at 78-79) to chin 347 = 271; checks nipple-navel 245 = 0.90 HH -> 272, hem band ratio -> 279; HH_B 275 (269-280). S: no head; 380 (350-400) from the hem band (14 vs A 12 px), nipple-bump size and ball spacing.',
  NS='nipple-to-nipple distance in the image (projected). A 170 and B 138 are compressed by the ~10-20 deg yaw (true +2-6 %). S 216 +-6 uses the estimated left nipple.',
  shoulder_width='outer deltoid to outer deltoid; only B shows both shoulders (333 px = 1.21 HH, +-10 px).',
  at_HH333='value x 333/HH, to compare with our front (1 HH = 333 px).'),
 method='Gridded 3-8x zooms read by eye (+-1-2 px raw) for landmarks and bump boxes; red-band segmentation (R>150, G<90, B<90) per column for the hem, +-2 px dark ink edges; per-column darkest-pixel trace for the under-curve ink; 3x3/5x5 means for colours; ellipse model (top..fold) for the exposed-area fraction.',
 not_used=['af7a4a11 (render)','2ce65b02 (render)','all feedback markups except 8f87779f for context','cb07da2d never opened'])
m['panels_computed']=c
m['ranges_at_HH333_px']={
 'nipple_centre_to_hem_top_ink':[9.9,18.8], 'ours_v16':26, 'ours_v14':21,
 'hem_band_incl_ink':[11.9,12.3], 'hem_red_fill':[7,9], 'ours_hem_band':13,
 'nipple_bump_bottom_to_hem_top_gap':[0,8.5],
 'nipple_to_fold':[55.2,76.5], 'ours_v16_nipple_to_fold':71,
 'exposed_below_hem_at_nipple':[28.0,54.7], 'exposed_note':'A (reclined, from below) 54.7; B 32.1; S 28.0. Ours v16 32.',
 'exposed_fraction_of_nipple_to_fold':[0.51,0.71], 'ours_v16_exposed_fraction':0.45,
 'hem_top_fraction_of_nipple_to_fold':[0.13,0.30], 'ours_v16_hem_top_fraction':0.37,
 'gap_between_medial_ends_at_hem':[29.8,56.1], 'gap_note':'A 29.8 is yaw-compressed (lower bound); B 52.1, S 56.1. Ours: medial ends do not reach the hem (stop ~27 px below it), visible ink break 96 px.',
 'medial_half_nipple_to_medial_end':[50.3,69.6], 'ours_v16_medial_half_to_ink_end':45,
 'lateral_half_nipple_to_lateral_end':{'A':61.6,'B':'>=30 (ink fades)','S':'>=20 (hidden by hair)','ours_v16':39},
 'breast_chord_width':{'A_near':131.2,'A_far_foreshortened':97.4,'B_far':75.1,'B_near_min':80,'S_right_min':96,'ours_v16':132},
 'deepest_point_medial_of_nipple':[5,8], 'ours_v16_deepest':'0 to +5 (flat 868-896, right breast)',
 'pale_strip_at_nipple_column':[7,10.5], 'pale_strip_medial':[3.5,5], 'pale_strip_all_samples':[3.5,15],
 'crescent_tip_above_nipple':[18.8,26.8], 'crescent_max_width':[18,30],
 'far_breast_silhouette_bulge_beyond_rib_line':[12,17]}
m['ranges_per_NS']={
 'nipple_to_hem_top':[0.059,0.112], 'ours_v16':0.143,
 'nipple_to_fold':[0.292,0.454], 'ours_v16':0.39,
 'exposed_below_hem':[0.148,0.324], 'ours_v16_exposed':0.176,
 'gap_between_medial_ends':[0.177,0.311], 'gap_frontal_B_S':[0.296,0.311],
 'medial_half':[0.300,0.413], 'ours_v16_medial_half':0.42,
 'NS_per_HH_projected':[0.503,0.568], 'ours_NS_per_HH':0.547}
m['ranges_per_HH']={
 'nipple_to_hem_top':[0.030,0.056], 'ours_v16':0.078,
 'nipple_to_fold':[0.166,0.230], 'ours_v16':0.213,
 'exposed_below_hem':[0.084,0.164], 'ours_v16':0.096,
 'breast_chord_width_near_A':0.394, 'ours':0.396,
 'breast_height_lowconf':[0.247,0.299], 'ours':0.348,
 'chest_width_at_nipple':{'B':0.836,'A_approx':0.90,'ours':0.98},
 'rib_width_at_fold':{'B':0.80,'A_approx':0.89,'ours':1.02},
 'shoulder_width_B':1.211}
m['shape']=dict(
 lower_pole='round U; every medial end climbs to the hem lower edge (A 711,543; B 609,541 and far 566,543; S 770,71 and 706,66), so each breast reads as a closed ball with sternum skin between; deepest point 5-6.5 px raw medial of the nipple; flat bottom spans 25-27 % of the chord in A and S (B ~54 %, small and shallow). Ours v16: flat bottom 63 % of the visible curve, medial end stays ~27 px under the hem.',
 medial_rise_angle_deg={'A':57,'S':36,'B':23},
 nipple_height_above_fold_fraction_lowconf={'A':0.77,'B':0.76,'ours_v16':0.62},
 upper_pole_fraction_lowconf={'A':0.23,'B':0.24,'ours_target_v16':0.38,'ours_side':0.40},
 outward_pointing='mild: nipple at or 3-5 px lateral of the chord centre in A; deepest point medial of the nipple; far nipples sit 27-30 px inside the far silhouette (A, B).',
 projection='not judgeable from these panels; the far breast bulges 10-17 px raw beyond the rib line (A, B) = small-moderate projection; take projection from the profile panels.',
 roundness_round_vs_teardrop='round (lower pole full and round, upper pole short); not teardrop in these panels.')
m['crop_top']=dict(
 hem_vs_nipple='hem top ink 10-19 px (HH333) below the nipple centre; the nipple bump bottom sits 0-8 px above the hem top; balls 1.5-10 px raw above it.',
 hem_path={'S_frontal':'straight bridge between the nipples, de-rotated centre dip 2.5-5 px raw (2-4 at HH333), falling 4-6 px per 30 px lateral of the nipples',
           'A_3q':'flat over the far breast, V-kink at x 680-685 (5-6 px below the far segment), arch over the near breast peaking at the nipple (+25 px)',
           'B_3q':'two near-straight runs, step at x ~575, near run flat 515-517 across the near breast',
           'ours_v16':'one arch per breast peaking at the nipples, 8 px centre dip, ends dropping 13 px'},
 band='12 px incl. top and bottom ink at HH333 in all three panels (red fill 7-9 px).',
 shirt_on_bust='white, taut, no folds; the near breast medial contour shows through as a crisp curve (thin ink on its upper part in A) from 19-27 px (HH333) above the nipple down into the hem and on into the under-curve; a narrow grey-lavender crescent (161-162,165-167,179-182) lies on the shadow side of that contour; grey/blue form shadow on the far breast outer side with bluish reflected light at the silhouette (A, B); grey side wedges (A, B, S); one tension streak from the neckline V toward the near breast (B only).',
 logo='entirely above the bumps; its lower edge 0-5 px above the near nipple bump top; its left end 0-20 px left of the near nipple (A ~0, B ~5, S ~20 raw). Ours: the nipple sits inside the logo box (E of DELIVERY).',
 neckline_V_to_nipple_line={'B':'34 px raw (0.12 HH)','A':'60-83 px raw (pose-distorted)'},
 sleeves='short white sleeves with red cuff bands; context only.')
m['K5_bumps']=dict(
 count='near breast 3 in all panels (ball, nipple, ball); far breast 1 (A), 2 (B, one ambiguous), S left 1 visible (hair hides the rest)',
 size_at_HH333={'nipple':[[23,25],[20,21]],'ball':[[11,15],[10,13]],'nipple_to_ball_width_ratio':[1.58,2.11]},
 spacing_at_HH333={'medial_ball':[24.8,29.8],'lateral_ball':[18.2,26.8],'mean_abs':25,'G2_current':23},
 level='balls level with the nipple within 0.5-4.5 px raw, except the S outer ball 11 px lower (follows the breast curve)',
 drawing='thin cool near-black ink arc (21-34,18-28,25-35) round the lower side, open toward the light (upper right); grey-lavender shadow (166-178,166-173,178-179) in the lower part; white top; thin white halo outside the ink.')
m['skin_and_tan']=dict(
 pale_strip='directly under the hem bottom ink; crisp (1-3 px transition); 7-10.5 px (HH333) at the nipple column, 3.5-5 medially; sometimes two-step (very pale then light tan); colour (243-252,191-214,162-187), e.g. A (249,208,180), S (246,214,185), B (244,200,168).',
 underboob='TAN, same as ribs/abdomen: lit (239,177,151) A near top; typical (226-230,153-164,126-137).',
 core_shadow_above_crease='5-8 px (HH333) band right above the crease: (200-215,128-150,100-128) S; (195,122,91) A medial; (187,106,78) B far.',
 light_line_under_crease='1-2 px (241-243,182-185,162-164) in S.',
 cast_shadow_under_far_breast='(184-191,110-117,82-89) on the ribs (A, B).',
 shirt_colours={'lit':[234,233,235],'crescent':[161,165,179],'far_side_shadow':[151,184,210]},
 hem_colours={'lit':[203,47,52],'shadow':[117,28,44]},
 ours_v16={'ink':[18,11,9],'core_shadow':[196,122,95],'core_band_px':10,'pale_strip':[230,189,160]})
m['ink_style']=dict(
 under_curve='inked, 1-3 px raw FWHM (about 1.5-3 at HH333), dark red-brown (42-76,7-21,2-6), thinner and lighter than the silhouette (2-5 px, near black); tapered, heaviest on the medial-lower and lateral-lower parts, lost in one place: A at the bottom (x 766-796), B at the lateral end (x 668-676), S left at the medial end.',
 crease='the under-curve ink is the crease; no separate crease line; narrow core shadow above it, light line below it (S).',
 highlights='no specular spots on the breasts or the underboob; glossy streaks are on the abdomen and ribs.',
 sweat='drops on the abdomen (A, B); in S one drop with a trail runs down the sternum gap between the breasts (705, 80-118).')
m['targets_for_our_front_HH333_nipple579_NS182']=dict(
 hem_top_ink=[589,598], hem_top_suggested=593, hem_bottom_suggested=605, band=12,
 fold_at_nipple=[640,651], exposed_px=[35,46], exposed_fraction=[0.51,0.71],
 medial_end_of_under_curve='climbs to the hem bottom edge about 62-65 px (0.34-0.36 NS; originals 0.30-0.41) medial of the nipple: x ~771-774 (her right) and ~826-829 (her left)',
 gap_between_medial_ends=[52,58], deepest_point='5-8 px medial of the nipple', lateral_end='~0.36 NS (65 px) lateral of the nipple (A only)',
 hem_path='straight bridge between the nipples, centre dip <= 4 px, falling only lateral of the nipples',
 pale_strip='9 px at the nipples, 4 px medially (matches RULES_V15)',
 K5='nipple bump 24x20, balls 14x12 at +-25 px (range 23-28), bump bottoms 0-8 px above the hem top',
 logo='move fully above the bumps: lower edge 0-5 px above the nipple bump top, left end at or a little left of her left nipple',
 shirt='show each breast medial contour through the shirt from ~20-27 px above the nipple line, with a narrow grey-lavender crescent on the shadow side; no slab between the breasts',
 confidence='medium for hem, bumps, gap, closure, colours; low for breast top/upper pole and for the S-based HH numbers')
m['contradictions']=[
 'Exposure: A 54.7 px (HH333) vs B 32.1 and S 28.0; A is reclined and seen from below. For a straight front use the B/S end and keep the round closed shape.',
 'Hem path: A and B arch over the near breast (3/4 view, raised arm in B) while S (most frontal) is a straight bridge with a 2-4 px centre dip. Use S for the front.',
 'Breast width per NS: A near 0.78 (medial side widened by yaw) vs B >= 0.48 and S >= 0.51 (lateral sides hidden). fix16 MEASURE.md cites 0.82-0.90 from the standing pages (other study group). Unresolved here.',
 'Gap: A 30 px (yaw-compressed lower bound) vs B 52 and S 56 at HH333.',
 'Nipple to hem top: A 10 vs B 19 px at HH333 (B near breast lifted by the arm); S 15.',
 'NS per HH: A and B 0.50-0.51 projected (true ~0.51-0.54) vs S 0.57 with an estimated HH; ours 0.55 is inside.',
 'Upper pole: crescent-tip estimate gives 0.23-0.24 of breast height vs our side view 0.40; the tip may sit below the true breast top and the low camera shortens the upper slope. Leave to the profile/standing groups.',
 'K5 spacing: originals mean +-25 px (18-30) at HH333 vs G2 +-23; nipple bump 23-25 x 20-21 vs G2 22 x 19.',
 'fix16 MEASURE.md: hem top ~5 px under the nipple, bare underside ~61 % of nipple-to-fold; here 10-19 px and 51-71 %. Same direction, different scale/landmark.',
 'Torso width: ours 0.98 HH at the bust vs B 0.84 and A ~0.90 (torso sides partly hidden by arms/straps): ours may be 7-17 % wide. Secondary; for the silhouette pass.']
json.dump(m,open('measurements.json','w'),indent=1)
print('ok', len(json.dumps(m)))
