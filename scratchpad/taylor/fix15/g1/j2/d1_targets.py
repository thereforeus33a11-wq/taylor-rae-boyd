import json
HH=330.0; CROWN_HH_ABOVE=6.95; SOLE=2382
crown_h=round(HH*CROWN_HH_ABOVE)  # 2294
T={ # name: (HH below crown, confidence, source)
 'crown':(0.0,'high','definition'),
 'eye line (iris centres)':(0.59,'high','originals A/C/D 0.57-0.60; all v14 heads already 0.58'),
 'chin':(1.00,'high','definition'),
 'shoulder top (outline where it leaves the hair)':(1.09,'medium','front/back/profile v14 all 1.08-1.10 below own crown; originals hidden'),
 'sleeve band bottom, outer arm (clothed)':(1.45,'medium','front-after-foot-fix 1811, profile 1819'),
 'nipple centre':(1.51,'medium','originals 1.54+-0.04 (A 1.49, B 1.56, D 1.56); 1.51 keeps both busts'),
 'crop hem CF lower edge':(1.62,'medium','spec 1.62; front-after-fix 1756, profile 1766'),
 'navel (cavity centre)':(2.42,'high','originals A 2.42, spec 2.43, profile v14'),
 'waistband top CF':(2.97,'high','originals A, spec 2.97'),
 'button':(3.04,'high','originals A 3.04, spec 3.04'),
 'crotch (front thigh-gap apex)':(3.32,'medium-high','originals A 3.31-3.36; ratio B/T; front v14 3.32'),
 'gluteal fold (back cheek centre; profile under-curve meets thigh)':(3.37,'medium','crotch + 0.05 HH (anatomy; v14 back apex-to-fold 17 px)'),
 'knee (patella centre)':(4.77,'medium','crotch + spec thigh 1.44; front v14 4.76, back ~4.77 after fix'),
 'ankle (malleolus)':(6.59,'medium','knee + spec shin 1.82'),
 'bare sole / ground':(6.95,'medium','ankle + spec foot 0.36 (anatomy)'),
}
out={}
for k,(hh,c,s) in T.items():
    h=crown_h-HH*hh
    out[k]={'HH_below_crown':hh,'h':round(h),'y_on_1664x2496_sole2382':round(SOLE-h),'confidence':c,'source':s}
garment={
 'waistband top, side seam at the hip outline (front, back) / mid-depth (profile)':{'h':1390,'tol':8,'HH_below_crown':round((crown_h-1390)/HH,2),'confidence':'medium-low'},
 'waistband top, CB (back) / rear contour (profile)':{'h':1456,'tol':8,'HH_below_crown':round((crown_h-1456)/HH,2),'confidence':'medium-low'},
 'leg opening at the hip outline':{'h':1300,'tol':12,'HH_below_crown':round((crown_h-1300)/HH,2),'confidence':'low'},
 'shorts gusset bottom (front) / crotch seam bottom (back)':{'h':1194,'tol':8,'confidence':'medium'},
 'back thigh-gap apex':{'h':1192,'tol':8,'confidence':'medium'},
}
json.dump({'canvas':{'HH_px':HH,'crown_h':crown_h,'sole_y':SOLE,'height_HH':CROWN_HH_ABOVE},'body':out,'garment':garment},open('G1_D1_targets.json','w'),indent=1)
for k,v in out.items(): print('%-70s HH %.2f  h %5d  y %5d'%(k,v['HH_below_crown'],v['h'],v['y_on_1664x2496_sole2382']))
for k,v in garment.items(): print(k,v)
