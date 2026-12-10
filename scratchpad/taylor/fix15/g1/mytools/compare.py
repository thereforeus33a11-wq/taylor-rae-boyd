# compare.py MEAS OUTJSON OUTPNG : originals vs spec canvas vs v14 views (all read-only numbers)
import json, sys
from PIL import Image, ImageDraw, ImageFont
M=json.load(open(sys.argv[1]))
LM=['eye','chin','nipple','navel','button','crotch','knee','sole']
# originals: per panel raw HH below the crown
orig={k:{l:M[k].get(l) for l in LM} for k in 'ABCD'}
# B: low camera; inflation estimate from its chin-navel against A (1.519 vs 1.422)
fB=M['A']['chin_to_navel']/M['B']['chin_to_navel']
best={'eye':round((M['A']['eye']+M['C']['eye']+M['D']['eye'])/3,3),
      'chin':1.0,
      'nipple':round((M['A']['nipple']+(1+M['B']['chin_to_nipple']*fB)+M['D']['nipple'])/3,3),
      'navel':round(M['A']['navel'],3),'button':round(M['A']['button'],3),'crotch':round(M['A']['crotch'],3),
      'knee':None,'sole':None}
rng={'eye':(0.517,0.605),'nipple':(1.42,1.594),'navel':(2.072,2.519),'button':(2.565,3.087),'crotch':(3.076,3.306)}
spec_y={'crown':110,'eye':283,'chin':430,'navel':887,'button':1084,'crotch':1223,'knee':1684,'sole':2382}
SOLE=2382; HH=320
spec={l:(None if l not in spec_y else round((spec_y[l]-110)/HH,3)) for l in LM}
# v14 frozen clean inputs, measured here and in RULES_V15 4.1 (y px). crotch: front = thigh-gap apex (gusset 1199); back/profile = gluteal fold
v14={'front':{'canvas':'1696x2528','crown':77,'eye':270,'chin':406,'nipple':579,'navel':850,'button':1057,'crotch':1172,'knee':1625,'sole':2401},
     'back':{'canvas':'1664x2496','crown':75,'crotch':1244,'knee':1693,'sole':2407,'_note':'crotch = gluteal fold at cheek centre; knee = popliteal crease (patella not visible)'},
     'herleft':{'canvas':'1664x2496','crown':87,'eye':285,'chin':424,'nipple':576,'navel':890,'crotch':1298,'knee':1662,'sole':2381,'_note':'crotch = gluteal fold (rear under-curve meets thigh); knee = patella centre'}}
af7={'crown':90,'eye':254,'chin':404,'navel':848,'button':1043,'crotch':1162,'knee':1620,'sole':2430,'_note':'RENDER, secondary. eyes rolled up, feet pointed (sole = toe tip)'}
def hh(v,l):
    if l not in v or not isinstance(v[l],(int,float)): return None
    H=(v['chin']-v['crown']) if 'chin' in v else None
    return None if H is None else round((v[l]-v['crown'])/H,3)
out={'definitions':'HH = crown (top of hair outline over the skull, ahoge excluded) to chin (chin skin bottom). h = px above the bare sole. Originals: h is placed on the spec canvas (crown h 2272, 320 px/HH), since no original shows the sole.',
     'B_camera_factor':round(fB,3),'originals_per_panel':orig,'originals_best_HH':best,'originals_range_HH':rng,
     'originals_best_h_on_spec_canvas':{l:(None if best[l] is None else round(2272-HH*best[l])) for l in LM},
     'spec_HH':spec,'spec_y':spec_y,'spec_h':{l:SOLE-y for l,y in spec_y.items()},
     'v14':{},'af7_render':{}}
for name,v in v14.items():
    r={'y':{l:v[l] for l in LM+['crown'] if l in v},'h':{l:v['sole']-v[l] for l in LM+['crown'] if l in v}}
    if 'chin' in v:
        r['own_HH_px']=v['chin']-v['crown']; r['HH_below_crown']={l:hh(v,l) for l in LM if l in v}
    out['v14'][name]=r
out['af7_render']={'y':{l:af7[l] for l in LM+['crown'] if l in af7},'HH_below_crown':{l:hh(af7,l) for l in LM if l in af7},'note':af7['_note']}
json.dump(out,open(sys.argv[2],'w'),indent=1)

# ---------- chart ----------
def font(sz,b=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),sz)
F=font(15); FB=font(15,True); FT=font(21,True); FS=font(13)
W,Hc=1560,1330; top=150; py=150  # px per HH
img=Image.new('RGB',(W,Hc),(255,255,255)); d=ImageDraw.Draw(img)
TXT=(25,25,25); TX2=(102,102,102); GRID=(232,232,232)
BLUE=(37,125,224); ORANGE=(244,114,48); VIOLET=(106,76,226); GREY=(150,150,150)
Y=lambda v: top+v*py
cols=[('ORIGINALS\n(comic art)',BLUE,best),('SPEC canvas\n(taylor_spec §1)',ORANGE,spec),
      ('v14 FRONT\n(own head 329 px)',VIOLET,out['v14']['front']['HH_below_crown']),
      ('v14 HERLEFT\n(own head 337 px)',VIOLET,out['v14']['herleft']['HH_below_crown']),
      ('render af7a4a11\n(NOT an original)',GREY,out['af7_render']['HH_below_crown'])]
x0=230; dx=255
d.text((24,16),'Taylor: landmark depth below the crown, in head heights (crown to chin), originals vs spec vs v14',fill=TXT,font=FT)
d.text((24,46),'Originals = measured in the comic panels (A standing = main source; B/C/D support; sheet G1_originals_landmarks.png). Bars = range over panels A-D.',fill=TX2,font=FS)
d.text((24,64),'Knee and sole: no original shows them (bike and seated panels foreshortened, standing panel cut below the crotch). Their spec values come from the render.',fill=TX2,font=FS)
d.text((24,82),'v14 views use their own crown-to-chin; the back view has no chin, so it is not on this chart (see table). Crotch: originals/front = where the thighs meet; profile = gluteal fold.',fill=TX2,font=FS)
for v in [0,1,2,3,4,5,6,7]:
    d.line([(150,Y(v)),(W-30,Y(v))],fill=GRID,width=1); d.text((112,Y(v)-9),f'{v}.0',fill=TX2,font=F)
d.text((24,top-30),'HH below crown',fill=TX2,font=FS)
for i,(t,c,vals) in enumerate(cols):
    x=x0+i*dx
    for j,ln in enumerate(t.split('\n')): d.text((x-d.textlength(ln,font=FB if j==0 else FS)/2,104+j*18),ln,fill=TXT if j==0 else TX2,font=FB if j==0 else FS)
# connectors per landmark
for l in LM:
    pts=[(x0+i*dx,Y(vals[l])) for i,(t,c,vals) in enumerate(cols) if vals.get(l) is not None]
    for a,b in zip(pts,pts[1:]): d.line([a,b],fill=(205,205,205),width=2)
# landmark names at the left (at the spec value, or originals)
for l in LM:
    v=spec[l] if spec.get(l) is not None else best[l]
    d.text((150-d.textlength(l,font=FB)-6+60, Y(v)-9),l,fill=TXT,font=FB) if False else None
used=[]
for i,(t,c,vals) in enumerate(cols):
    x=x0+i*dx
    if i==0:
        for n,(l,(a,b)) in enumerate(rng.items()):
            xb=x-30-(12 if l=='crotch' else 0)
            d.line([(xb,Y(a)),(xb,Y(b))],fill=BLUE,width=3); d.line([(xb-5,Y(a)),(xb+5,Y(a))],fill=BLUE,width=2); d.line([(xb-5,Y(b)),(xb+5,Y(b))],fill=BLUE,width=2)
    for l in LM:
        v=vals.get(l)
        if v is None:
            if i==0:
                yv=Y(spec[l]); d.rounded_rectangle([x-22,yv-3,x+22,yv+3],radius=3,outline=BLUE,width=1)
                d.text((x+28,yv-9),f'{l}: no original',fill=TXT,font=F)
            continue
        yv=Y(v); d.rounded_rectangle([x-22,yv-3,x+22,yv+3],radius=3,fill=c)
        lab=f'{l} {v:.2f}'
        d.text((x+28,yv-9),lab,fill=TXT,font=F)
# deltas callout
yb=Y(7.25)+12
notes=['Originals vs spec: eye 0.59 vs 0.54 (+0.05: spec eye line 16 px too high at 320 px/HH); navel 2.42 vs 2.43 and button 3.04 vs 3.04 agree;',
       'crotch 3.31 vs 3.48 (originals 0.17 HH = 54 px HIGHER); nipple 1.53 (spec has none). Knee and sole cannot be checked against any original.',
       'v14 front vs originals: eye, nipple and crotch agree; navel 2.35 and button 2.98 sit 0.06-0.08 HH (20-25 px) high; knee 4.71 vs spec 4.92.']
for k,n in enumerate(notes): d.text((24,yb+k*20),n,fill=TXT if k<2 else TX2,font=F)
img.save(sys.argv[3]); print(sys.argv[3],img.size)
print(json.dumps({k:out[k] for k in ['originals_best_HH','originals_best_h_on_spec_canvas','spec_HH']},indent=0))
for n,r in out['v14'].items(): print(n,r.get('HH_below_crown'),r['h'])
print('af7',out['af7_render']['HH_below_crown'])
