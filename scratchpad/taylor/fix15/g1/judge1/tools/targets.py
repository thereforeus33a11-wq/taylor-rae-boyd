# G1-D targets (judge 1). Crown-relative px with HH = 333; h = px above the bare sole; common frame = crown y 89, sole y 2380.
import json
HH=333; SOLE_REL=2291
T={  # px below the crown
 'crown':0,'eye':193,'chin':333,'shoulder':361,'nipple':503,'crop_hem_cf':537,'navel':799,
 'side_waistband':903,'cb_waistband':869,'cf_waistband':989,'button':1009,'side_seam_leg_opening':1000,
 'crotch':1095,'gusset_clothed':1105,'crotch_back':1108,'rear_hem_back':1027,'fold':1125,
 'knee':1574,'knee_joint_line':1609,'ankle':2179,'sole':2291}
crown={'front':78,'back':77,'herleft':89}
now={
 'front':{'eye':270.1,'chin':408,'shoulder':437.5,'nipple':578.5,'crop_hem_cf':615,'navel':851,'side_waistband':1000,
          'cf_waistband':1035,'button':1058,'side_seam_leg_opening':1150,'crotch':1173,'gusset_clothed':1199.5,
          'knee':1648,'knee_joint_line':1688,'ankle':2252,'sole':2401},
 'back':{'shoulder':440,'side_waistband':979,'cb_waistband':946,'side_seam_leg_opening':1076,'rear_hem_back':1131,
         'crotch_back':1229,'fold':1246,'knee_joint_line':1692,'ankle':2279,'sole':2406},
 'herleft':{'eye':284.6,'chin':425,'shoulder':451,'nipple':575.5,'crop_hem_cf':614,'navel':888.5,'side_waistband':989,
            'cb_waistband':993,'cf_waistband':1074,'side_seam_leg_opening':1092,'rear_hem_back':1150,'fold':1298,
            'knee':1666,'knee_joint_line':1690,'ankle':2268,'sole':2380},
}
out={'HH':HH,'crown_to_sole':SOLE_REL,'targets_crown_rel':T,
     'targets_h':{k:SOLE_REL-v for k,v in T.items()},
     'targets_common_frame_y':{k:89+v for k,v in T.items()},
     'targets_HH_below_crown':{k:round(v/HH,3) for k,v in T.items()},'views':{}}
for v,c in crown.items():
    rows={}
    for k,y in now[v].items():
        ty=c+T[k]; rows[k]={'now_y':y,'now_crown_rel':round(y-c,1),'target_y_own_frame':ty,'move_px':round(ty-y,1),
                            'needs_move':abs(ty-y)>8}
    out['views'][v]={'crown_y':c,'target_sole_y_own_frame':c+SOLE_REL,'rigid_shift_to_common_frame':89-c,'landmarks':rows}
json.dump(out,open('G1_targets.json','w'),indent=1)
for v in out['views']:
    print(v, out['views'][v]['target_sole_y_own_frame'])
    for k,r in out['views'][v]['landmarks'].items():
        print('   %-22s now %7.1f (rel %6.1f) target %5d move %+6.1f %s'%(k,r['now_y'],r['now_crown_rel'],r['target_y_own_frame'],r['move_px'],'MOVE' if r['needs_move'] else ''))
print({k:SOLE_REL-v for k,v in T.items()})
