import sys, json; sys.path.insert(0,'.')
import numpy as np
from draw import *
from R_data import R
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/'
c=Crop('12798f63-image.png',(0,0,860,895),1)
c.d.rectangle([150,0,630,152],outline=(0,255,255),width=3)
c.text((632,4),'zoom (sheet R1)',17,fill=(0,255,255))
# midline: linea alba line points
c.line([(463,0),(483,90),(545,240)],(255,255,255,255),3,dash=8)
c.text((548,236),'linea alba / midline',17,anchor='la',off=(6,0))
c.dot(R['navel'],8,fill=(255,200,0)); c.text(R['navel'],'navel (563,455)',17,anchor='la',off=(14,-8))
c.dot(R['N'][:2],7,fill=(60,255,90)); c.text(R['N'][:2],'nipple bump (276,26)',17,anchor='la',off=(-60,30))
c.line([R['N'][:2],R['navel']],(255,200,0,200),2,dash=6); c.text((420,240),'516 px',17,anchor='ra',off=(-6,0),fill=(255,220,120))
# torso silhouettes
c.line([(150,178),(120,330)],(255,120,120,255),3,dash=6); c.line([(130,600),(85,695)],(255,120,120,255),3)
c.line([(660,440),(650,700)],(255,120,120,255),3)
c.text((90,700),'near flank (her right)',16,anchor='la',off=(0,6),fill=(255,170,170))
c.text((655,700),'far flank',16,anchor='la',off=(-40,6),fill=(255,170,170))
H=header(860,['R = 12798f63, whole panel at 1x (860x895)',
 'Low camera (~25-30 deg below the bust, see STUDY 2.1), torso turned',
 '15-25 deg toward image right (her left side away), rolled 10-20 deg.',
 'No head, no second nipple, no shoulders: scale is estimated from',
 'K5 spacing, hem band and nipple-to-navel (HH-equivalent 550, 460-630).'],size=21)
col=json.load(open('../work/R_colours.json'))
keys=['pale_strip_nipple_col','pale_strip_medial','lens_upper_just_below_pale','lens_core_shadow','lens_core_medial','under_curve_ink_darkest','rib_skin_below_fold','sternum_gap_skin_under_hem','sternum_gap_pale_strip','abdomen_lit','far_breast_lower_pole_shadow','shirt_white','shirt_tension_line','shirt_side_shadow','bump_shadow_fill','bump_ink_darkest','hem_red_fill','hem_top_ink_darkest','hem_bottom_ink_darkest']
items=[(k.replace('_',' '),col[k]['rgb'],tuple(col[k]['box'])) for k in keys]
sw=swatches(items,w=860,cols=2,size=18)
swh=header(860,['Colours sampled in R (box medians; "darkest" = darkest pixel in the box)'],size=20)
out=stack([H,c.im,swh,sw])
out.save(OUT+'sheet_R2_12798f63_context_colours.png'); print(out.size)
