# G1 decision: targets (px below the crown, 1 HH = 333 px, crown->bare sole 2291 px) and v14 'now' values, crown-relative.
import json, sys
HH=333; T=2291; CROWN_Y=89; SOLE_Y=2380
CROWN={'front':78,'back':77,'herleft':89}
# name: (target crown-rel, tol, class, {view: v14 now crown-rel or None})
R=[
 ('crown',0,0,'P',{'front':0,'back':0,'herleft':0}),
 ('eye line (iris centres)',194,8,'P',{'front':192.1,'herleft':195.6}),
 ('chin',333,8,'P',{'front':330,'herleft':336}),
 ('shoulder top',361,8,'P',{'front':359.5,'back':363,'herleft':362}),
 ('sleeve band bottom, outer arm (garment)',477,8,'G',{'front':482,'back':509,'herleft':472}),
 ('nipple centre',501,8,'P',{'front':500.5,'herleft':486.5}),
 ('crop hem, CF lower edge (garment)',537,8,'G',{'front':537,'herleft':525}),
 ('navel (cavity centre)',799,8,'P',{'front':773.2,'herleft':799.5}),
 ('waistband top, centre back (garment)',869,8,'G',{'back':869,'herleft':904}),
 ('waistband top, side at hip outline / profile mid-depth (garment)',903,8,'G',{'front':922,'back':902,'herleft':900}),
 ('waistband top, centre front (garment)',989,8,'G',{'front':957,'herleft':985}),
 ('button (garment)',1009,8,'G',{'front':980}),
 ('leg opening at the side seam / profile outer-hip apex (garment)',1000,8,'G',{'front':1065,'back':1000,'herleft':1003}),
 ('rear hem at cheek centre / profile rear contour (garment)',1024,8,'G',{'back':1054,'herleft':1061}),
 ('crotch = thigh-gap apex (front and back, bare)',1095,8,'P',{'front':1095,'back':1152}),
 ('clothed gusset bottom (front and back)',1100,8,'G',{'front':1120,'back':1153}),
 ('gluteal fold (back cheek centre / profile kink)',1120,8,'P',{'back':1169,'herleft':1209}),
 ('knee joint line (front patella apex / back+profile popliteal crease)',1608,8,'P',{'front':1610,'back':1615,'herleft':1600}),
 ('knee, patella centre (secondary)',1572,12,'S',{'front':1568,'herleft':1583}),
 ('calf, widest (secondary)',1780,15,'S',{'front':1775,'back':1815,'herleft':1780}),
 ('ankle, narrowest (secondary)',2085,15,'S',{'front':2082,'back':2136,'herleft':2088}),
 ('ankle bone (malleolus)',2177,8,'P',{'front':2174,'back':2202,'herleft':2179}),
 ('bare sole (ground)',2291,0,'P',{'front':2323,'back':2329,'herleft':2291}),
]
# planned results after the G1 moves (crown-rel), where a view moves
PLAN={
 'sleeve band bottom, outer arm (garment)':{'back':477},
 'nipple centre':{'herleft':501},
 'crop hem, CF lower edge (garment)':{'herleft':537},
 'navel (cavity centre)':{'front':799},
 'waistband top, centre back (garment)':{'herleft':869},
 'waistband top, side at hip outline / profile mid-depth (garment)':{'front':903},
 'waistband top, centre front (garment)':{'front':989},
 'button (garment)':{'front':1009},
 'leg opening at the side seam / profile outer-hip apex (garment)':{'front':1000},
 'rear hem at cheek centre / profile rear contour (garment)':{'back':1024,'herleft':1024},
 'crotch = thigh-gap apex (front and back, bare)':{'back':1095},
 'clothed gusset bottom (front and back)':{'front':1100,'back':1096},
 'gluteal fold (back cheek centre / profile kink)':{'back':1120,'herleft':1120},
 'calf, widest (secondary)':{'back':1789},
 'ankle, narrowest (secondary)':{'back':2109},
 'ankle bone (malleolus)':{'back':2175},
 'bare sole (ground)':{'front':2291,'back':2291},
}
out={'HH_px':HH,'crown_to_sole_px':T,'common_frame':{'crown_y':CROWN_Y,'bare_sole_y':SOLE_Y,
     'integer_shift_after_edits':{'front':11,'back':12,'herleft':0,'herright':0}},
     'v14_crown_y':CROWN,'rows':[]}
for name,t,tol,cls,now in R:
    row={'landmark':name,'class':{'P':'primary','G':'garment','S':'secondary'}[cls],
         'target_below_crown':t,'HH':round(t/HH,3),'h':T-t,'common_y':CROWN_Y+t,'tol':tol,'views':{}}
    for v,n in now.items():
        own_now=CROWN[v]+n
        pl=PLAN.get(name,{}).get(v)
        row['views'][v]={'now_below_crown':n,'now_own_y':round(own_now,1),'off_now':round(n-t,1),
                         'move_px_own':(round(pl-n,1) if pl is not None else 0),
                         'target_own_y_before_shift':round(CROWN[v]+t,1)}
    out['rows'].append(row)
json.dump(out,open(sys.argv[1],'w'),indent=1)
for r in out['rows']:
    print(f"{r['landmark'][:58]:58s} {r['target_below_crown']:5d} {r['HH']:5.2f} {r['h']:5d} {r['common_y']:5d}", {v:(d['off_now'],d['move_px_own']) for v,d in r['views'].items()})
