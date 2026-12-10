import sys, json
sys.path.insert(0,'.')
import numpy as np
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
A=np.asarray(Image.open(U+'9a2d88df-image.jpg').convert('RGB').rotate(25,resample=Image.NEAREST,center=(1880,800))).astype(int)
B=np.asarray(Image.open(U+'7570699c-image.png').convert('RGB')).astype(int)
SA={
 'A_near_underboob_highlight':(1960,814,1992,826),
 'A_near_band_just_under_hem':(1955,799,1995,803),
 'A_near_underboob_mid_lateral':(2010,815,2030,825),
 'A_near_underboob_medial_shadow':(1915,812,1930,822),
 'A_near_rim_above_crease':(1980,840,2000,843),
 'A_near_crease_ink':(1985,845,1998,848),
 'A_below_crease_ribs':(1975,853,2000,862),
 'A_sternum_gap':(1860,812,1880,830),
 'A_abdomen_lit':(1850,900,1875,925),
 'A_far_underboob_highlight':(1724,806,1744,811),
 'A_far_underboob_shadow':(1755,812,1780,820),
 'A_shirt_white':(1810,760,1830,772),
 'A_shirt_shade_far_top':(1712,745,1722,758),
 'A_hem_red':(1940,784,1960,788),
 'A_nipple_bump_highlight_near':(1968,744,1984,752),
}
SB={
 'B_right_band_just_under_hem':(800,738,840,741),
 'B_right_underboob_mid':(815,748,850,756),
 'B_right_underboob_near_crease':(830,761,850,766),
 'B_right_crease_ink':(835,768,853,770),
 'B_below_crease_ribs':(830,774,850,782),
 'B_sternum_gap':(733,745,748,760),
 'B_left_underboob':(640,733,662,745),
 'B_shirt_white':(700,650,740,680),
 'B_hem_red':(760,725,800,729),
 'B_nipple_bump_core':(843,700,857,708),
}
out={}
for nm,(x0,y0,x1,y1) in list(SA.items()):
    P=A[y0:y1,x0:x1].reshape(-1,3); out[nm]={'box_rot25':[x0,y0,x1,y1],'median_rgb':[int(v) for v in np.median(P,0)],'std':[round(float(v),1) for v in P.std(0)]}
for nm,(x0,y0,x1,y1) in list(SB.items()):
    P=B[y0:y1,x0:x1].reshape(-1,3); out[nm]={'box':[x0,y0,x1,y1],'median_rgb':[int(v) for v in np.median(P,0)],'std':[round(float(v),1) for v in P.std(0)]}
for k,v in out.items(): print(k, v['median_rgb'], v['std'], '#%02X%02X%02X'%tuple(v['median_rgb']))
json.dump(out,open('colours.json','w'),indent=1)
