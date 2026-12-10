import sys, json; sys.path.insert(0,'.')
import numpy as np
from R_data import R
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/'
C=json.load(open('../work/compare.json')); col=json.load(open('../work/R_colours.json'))
HH=550; HHlo=460; HHhi=630
def at333(v): return dict(raw=round(v,1), at333=round(v*333/HH,1), at333_range=[round(v*333/HHhi,1),round(v*333/HHlo,1)], per_band=round(v/16.4,2), per_NF=round(v/95.4,2))
S_HH=410
def s333(v): return dict(raw=v, at333_HH410=round(v*333/S_HH,1), at333_range_HH400_414=[round(v*333/414,1),round(v*333/400,1)], near_front_value_at_HH380=round(v*333/380,1))
J={
 'meta':{'study':'fix17 chest study, group "Other originals (from below, bike, lying)"',
   'truth':'user originals only; renders af7a4a11/2ce65b02 and feedback markups not used; 8f87779f not needed; cb07da2d never opened',
   'coords':'raw pixels of each upload, x right, y down',
   'at333':'length rescaled to our front scale, 1 HH = 333 px'},
 'provenance':{
   'independent_chest_drawings_in_all_originals':['A 58a6821a','B 6df88b20 (main)','S 7570699c (= 6df88b20 top strip)','TR 9a2d88df top-right (= 0d02bfb4)','R 12798f63'],
   'this_group_new_evidence':'R 12798f63 only',
   'copies':[
     dict(copy='12798f63 / 24536e9f / c3531d4f',same_as='R',method='md5 identical'),
     dict(copy='33a7fbe2 top-left panel (+ re-uploads 8cf32e8e a79e8729 b79e8701 cedb4680, same md5)',same_as='R 12798f63',scale_copy_per_original=0.5225,ncc=0.882),
     dict(copy='33a7fbe2 middle (shrug) panel',same_as='7570699c',scale=0.5205,ncc=0.956),
     dict(copy='6df88b20 top strip y0-128 (near-front "S")',same_as='7570699c at y+667',scale=1.0,ncc=0.997),
     dict(copy='33a7fbe2 bike panel',same_as='6df88b20 main (near-front "B")',scale=0.522,ncc=0.955),
     dict(copy='f0e82b9e bottom (sitting) panel (+ 3e750ecf 51a623d1 9be6ed5d, same md5)',same_as='58a6821a (near-front "A")',mapping='58a = 0.6435*f0e + (-1,-1566)',ncc=0.951,
          note='f0e is a smoothed ~1.55x upscale: bump ink arcs are lost and edges show colour fringes (work/A_vs_f0e_bumps.png). Do not use f0e for ink weight or bump drawing.'),
     dict(copy='05b4bed0 top-right panel',same_as='0d02bfb4 = 9a2d88df top-right (three-quarter "A")',scale=0.649,ncc=0.964,note='textless variant page, smoothed, different face; bust identical'),
   ],
   'no_chest':['f0e82b9e top-left, top-right, middle-right panels','f0e82b9e middle-left (scream) panel: bust hidden behind SFX lettering and hair','05b4bed0 bike/foot, butt and eye panels','33a7fbe2 face, belly and face panels'],
 },
 'HH_check_S_7570699c':dict(source='33a7fbe2 shrug panel (page px)',crown=(420,371),chin=(408,586),irises=[(375.2,496.9),(448.4,500.8)],
   HH_crown_chin_page=215.3, HH_eye_chin_page=round(87.2/0.42,1), eye_level_fraction=0.595,
   HH_in_7570699c_px=[round(207.6/0.5205,1),round(215.3/0.5205,1)], HH_mean=405, three_quarter_group_value=410,
   conclusion='S HH is 405-410, not 380 (near-front estimate). Near-front S values at333 are 7 % (x0.927) too large.',
   S_corrected={k:s333(v) for k,v in dict(nipple_to_hem_top=17,nipple_to_hem_bottom=31,hem_band=14,nipple_to_fold=63,exposed=32,gap=63.9,NS_est=216,nipple_bump_w=27.5,nipple_bump_h=24,ball_w=15.6,ball_offset_medial=31,ball_offset_lateral=28).items()},
   shoulder_width_page=257, shoulder_width_7570699c=round(257/0.5205), shoulder_note='outer sleeve to outer sleeve, puffed sleeves in a shrug; three-quarter group 493'),
 'R_12798f63':dict(
   panel='12798f63 (860x895), torso with both gloved hands on the belly; 33a7fbe2 page panel 1',
   bust_crop=[150,0,630,152],
   view=dict(camera='low, about 25-30 deg below the bust (band foreshortened to 0.875 of its width-based value; nipple-to-hem separation large)',
             yaw='15-25 deg toward image right: her left side away; navel 85 px from the far flank vs 470 px from the near flank',
             roll='hem reference -17 deg (bump row -16.7, medial hem -16 to -19.5); torso midline about -10 deg from vertical',
             caveat='No head, no second nipple, no shoulders, panel top cuts 9 px above the nipple bump: upper pole, breast height, projection and NS are not measurable. View direction could be argued either way; the large nipple-to-hem separation and the vertical foreshortening of the band favour a low camera.'),
   frame='hem frame: u along -17 deg (medial +), v perpendicular, down +',
   normalisers=dict(HH_equivalent=HH,HH_range=[HHlo,HHhi],
     estimates={'K5 ball spacing (+-41.8 vs originals +-24.4 at333)':570,'hem band corrected for foreshortening (16.4/0.875 vs 11.75 at333)':513,'hem band uncorrected':465,'nipple bump width (33 vs 22-29 at333)':'379-500','ball width (22.5 vs 10-15 at333)':'500-750','nipple to navel 516 px / 0.90-0.94 HH':'549-573 (more if the abdomen is foreshortened)'},
     band_px=16.4, NF_px=95.4, ball_spacing_px=83.6),
   landmarks=R,
   measurements={
     'nipple_to_hem_top':at333(40.0),'nipple_to_hem_bottom':at333(56.5),'hem_band_perp':at333(16.4),'hem_band_vertical':'19 px median (16-26)',
     'pale_strip_perp_at_nipple':at333(10.5),'exposed_hem_bottom_to_fold_at_nipple':at333(38.9),'nipple_to_fold_NF':at333(95.4),
     'near_chord_visible':at333(177.7),'depth_below_chord':at333(22.9),'gap_medial_to_medial':at333(130.5),
     'near_medial_end_from_midline':at333(81.0),'far_medial_end_from_midline':at333(49.2),'nipple_from_midline_yaw_inflated':at333(186.7),
     'lowest_point_lateral_of_nipple':at333(14.7),
     'nipple_bump_wh':[at333(33),at333(33)],'ball_lateral_wh':[at333(24),at333(15)],'ball_medial_wh':[at333(21),at333(16)],
     'ball_offsets_du':[-42.9,40.7],'ball_offsets_dv_below_nipple':[6.8,7.2],
     'bump_bottom_above_hem_top':dict(nipple=at333(25.6),ball_lateral=at333(32.8),ball_medial=at333(22.0)),
     'nipple_to_navel_px':516.1},
   ratios={k:round(v,3) for k,v in C['R 12798f63'].items() if k not in('norm_curve','hem_levels')},
   shape=dict(type='round U lune under the hem (same U as A, B, S, TR in NF units: sheet_C)',
     medial_end='climbs into the hem bottom ink (2 px below it) at (392,44); medial side leaves at 31 deg below the hem reference',
     lateral_end='open: the ink thins to 1 px and fades out at (236,129), 14 px below the hem bottom; the shaded lens closes it',
     flat_bottom_fraction=0.24, nipple_along_chord_from_medial=0.61, lowest_point='0.15 NF lateral of the nipple (yaw: near breast turned to camera; TR shows -0.21 for the same reason)',
     far_breast='only a thin straight medial-lower sliver: ink from (521,20) to (587,40), 34 deg off the hem, medial end at the pale strip (519,14), lateral end at the far contour; nipple and upper part out of frame'),
   crop_top=dict(hem_path='straight diagonal bridge: local slope -16 deg (sternum), -19.5 (medial of nipple), -24 (over nipple), -33 (lateral, wrapping to the side). Relative to the sternum line it is 8 px lower at the nipple and 17 px lower 26 px lateral of it. No visible centre dip (bottom ink straight within 2 px across x 440-520). Does not arch over the breast.',
     band='16.4 px perp (19 vertical); top ink 2 px dark purple-maroon (80,0,34), red fill 11-12 px (198,40,34), bottom ink 3-4 px (53,6,3)',
     shirt='taut white (236,234,235); two long thin blue-grey tension streaks (157,164,191) run from the bump row down-lateral, parallel to the hem; lavender-grey shadow (212,217,227) on the lateral side; no folds or sag. Upper bust out of frame.'),
   K5=dict(count='3 on the near breast (ball, nipple, ball) in a row parallel to the hem (-16.7 deg); far breast bumps out of frame',
     drawing='circle outline with the ink arc on the lower-right (open to the upper-left light), blue-grey shadow fill (155,160,177) lower-right, white top, thin white halo; ink near-black (12,5,14)',
     nipple_bump='33 x 33 px (20 x 20 at333)', balls='24 x 15 and 21 x 16 (13-14.5 x 9-10 at333)', width_ratio=1.47,
     spacing='-42.9 / +40.7 px (-26 / +24.6 at333); balls 7 px below the nipple centre (follow the curve)',
     vs_hem='bump bottoms 22-33 px above the hem top (1.3-2.0 bands; 13-20 at333): the bumps are NOT on the hem in R'),
   skin={'pale strip':'directly under the hem bottom ink, crisp, (247,209,184) at the nipple column, 10.5 px perp (0.64 band), 11-12 at x 340, pinching to ~5 px at the lens medial tip; continues across the sternum gap as a straight pale band (243-246,202-206,176-180) 7-12 px wide that, at x 400-470, sits 3-7 px below the hem with a warm mid-tan strip (221-233,163-171,120-124) between',
     'underboob':'the whole exposed lens is in shadow: (213,147,124) just under the strip, core (190,116,86), medial tip lighter (224,173,140). Tan, not pale. Darker than frontal panels because of the low camera and top light.',
     'below the fold':'lit tan rib skin (226,154,127), no cast shadow under the near breast',
     'sternum gap':'tan (225,157,130); a sweat drop with a faint trail on the midline at (465,103-118), 60-75 px below the hem (same motif as S and TR)',
     'colours':{k:dict(box=v['box'],rgb=v['rgb'],hex=v['hex']) for k,v in col.items()}},
   ink=dict(under_curve='dark red-brown (45,6,0), tapered: 1 px at the lateral end, 3 px at the bottom, 2 px medially, fading into the hem; lost (no ink) at x 318-338, about 45-60 px medial of the nipple',
     contours='3-4 px near-black (arm contour)', crease='no separate crease line; the under-curve ink is the crease', highlights='no specular spots on the breast; glossy streaks on the abdomen', cel='lens filled with one shadow tone plus the pale strip; flat cel steps'),
 ),
 'cross_panel_ratios':{k:{kk:round(vv,3) for kk,vv in v.items() if kk not in('norm_curve','hem_levels')} for k,v in C.items()},
 'cross_panel_extra':{'gap_per_ball_spacing':{'R':1.56,'A':'0.53 (yaw lower bound)','B':1.21,'S':1.24,'TR':1.10},
                      'bump_bottom_to_hem_top_per_band':{'R':1.56,'A':0.0,'B':0.70,'S':'0.30-0.44','TR':'0.83-1.03'}},
 'confirm_contradict':{
   'size':'CONFIRMS: R NF 58 at333 (51-69) and visible chord >=108 (94-129) sit inside near-front (NF 55-77, chord 131) and three-quarter (NF 51-78, chord 100-125). Not wider than ours.',
   'roundness':'CONFIRMS: same U in NF units; flat bottom 24 % (near-front 25-27 %); steep medial side climbing into the hem. Lateral closure is NOT consistent across drawings (R open, A closed, B fades, S behind hair).',
   'hem_height':'PARTLY CONTRADICTS: R hangs the hem lower: top at 0.42 NF (others 0.13-0.30), exposed 0.41 NF (others 0.51-0.71), 2.44 bands of shirt between nipple and hem (others 0.83-1.93), bumps 1.3-2.0 bands above the hem (others 0-1.0). In band units R still exposes 2.37 bands, the same as frontal B and S. R is the only arms-down drawing.',
   'underboob':'CONFIRMS a full round lower pole below a straight hem with sternum skin between the breasts; medial closure into the hem in all five drawings.',
   'gap':'CONTRADICTS mildly: R gap is 1.56 ball spacings, wider than B/S/TR (1.10-1.24); 79 at333 (69-94) vs 52-59.',
   'tan':'CONFIRMS pale strip under the hem + tan underboob. Mild contradiction: R carries the pale band across the sternum gap at 7-12 px (others 1-5 px there).',
   'bumps':'CONFIRMS 3 bumps per breast, size and spacing (+-25 at333, nipple 20 at333); CONTRADICTS "bumps sit on the hem" for R (13-20 at333 above it).'},
}
json.dump(J,open(OUT+'measurements.json','w'),indent=1,default=lambda o: o.tolist() if hasattr(o,'tolist') else str(o))
print('ok')
