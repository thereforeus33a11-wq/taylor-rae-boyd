import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'tools'); from draw import *
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
sys.path.insert(0,P+'fix17/chest_study/study_near_front/tools'); import data as NF
A3=json.load(open(P+'fix17/chest_study/study_three_quarter/work/landmarks.json'))
CF=json.load(open('work/computed_front.json'))['front']
curves=[]
def add(name,pts,N,s,sign,hb,col,width=3,mid=None):
    curves.append(dict(name=name,pts=[((x-N[0])*s*sign,(y-N[1])*s) for x,y in pts],hb=(hb-N[1])*s,col=col,w=width,mid=None if mid is None else (mid-N[0])*s*sign))
add('A 58a6821a near (3/4, reclined)',NF.A['under_near'],(781,505),333/335,-1,527,(230,120,0))
add('B 6df88b20 near (3/4)',NF.B['under_near'],(650.5,498.5),333/275,-1,523.5,(200,0,160))
add('S 6df88b20 strip right (near frontal)',NF.S['under_R'],(849,39),333/380,-1,70,(150,80,0),mid=742)
a=A3['A']; add('9a2d88df/0d02bfb4 near (~18 deg)',a['near_curve'],a['nip_near'],333/404,-1,a['hem_bot_near'],(0,140,0))
b=A3['B']; add('7570699c right (frontal)',b['right_curve']+b['right_curve_hidden'],b['nip_R'],333/410,-1,b['hem_bot_R'],(0,90,255),mid=b['midline_x'])
for k,col in [('v14_clothed',(0,0,0)),('v16_clothed',(220,0,0)),('v14_bare',(120,120,120))]:
    r=CF[k]; pts=[tuple(p) for p in r['undercurve_trace_x_y']]
    hb=r.get('hem_bot_at_nipple_y',None)
    add('OURS '+k.replace('_',' '),pts,(709,579),333/331,1,hb if hb else 579,col,width=4 if 'clothed' in k else 2,mid=800)
    if not hb: curves[-1]['hb']=None
SC=4; X0,X1,Y0,Y1=-95,115,-5,90
W,H=int((X1-X0)*SC),int((Y1-Y0)*SC)
im=Image.new('RGB',(W+520,H+120),'white'); d=ImageDraw.Draw(im)
def T(u,v): return (20+(u-X0)*SC, 70+(v-Y0)*SC)
text(d,(20,8),'UNDER-CURVE SHAPES at the same scale (@333 px), nipple at the origin, MEDIAL to the right (all mirrored to match)',sz=18,bold=True)
text(d,(20,34),'thick line = under-curve; short horizontal tick of the same colour = that panel\'s hem BOTTOM at the nipple column; dotted vertical = bust midline (frontal panels and ours)',sz=13)
for u in range(-90,116,10):
    d.line([T(u,Y0),T(u,Y1)],fill=(235,235,235) if u%50 else (200,200,200))
for v in range(0,91,10):
    d.line([T(X0,v),T(X1,v)],fill=(235,235,235) if v%50 else (200,200,200))
    text(d,(T(X0,v)[0]-18,T(X0,v)[1]-7),str(v),sz=11,fill=(120,120,120))
for u in range(-90,116,30): text(d,(T(u,Y1)[0]-8,T(u,Y1)[1]+4),str(u),sz=11,fill=(120,120,120))
d.line([T(0,Y0),T(0,Y1)],fill=(160,160,160),width=1); dot(d,T(0,0),6,(255,255,255))
text(d,(T(0,0)[0]+8,T(0,0)[1]-4),'nipple',sz=12)
text(d,(T(80,Y1)[0],T(80,Y1)[1]+18),'medial ->',sz=13,bold=True); text(d,(T(-90,Y1)[0],T(-90,Y1)[1]+18),'<- lateral',sz=13,bold=True)
for c in curves:
    pp=[T(u,v) for u,v in c['pts']]
    d.line(pp,fill=c['col'],width=c['w'])
    if c['hb'] is not None: d.line([T(-12,c['hb']),T(12,c['hb'])],fill=c['col'],width=3)
    if c['mid'] is not None: dashed(d,T(c['mid'],Y0),T(c['mid'],Y1),c['col'],width=1,dash=3,gap=5)
    dot(d,pp[0],4,c['col']); dot(d,pp[-1],4,c['col'])
lx=W+40
for j,c in enumerate(curves):
    d.line([(lx,90+j*26),(lx+40,90+j*26)],fill=c['col'],width=c['w']); text(d,(lx+48,82+j*26),c['name'],sz=13)
notes=['Reading:','- Originals: each under-curve rises steeply at its medial','  end into the hem (closed ball), deepest at or a bit','  medial of the nipple, round bottom.',
       '- Ours v14: long shallow medial run (27 deg), ends','  14 px under the hem; v16: flat bottom, medial end','  21 px under the hem, short and low.',
       '- Depth below the nipple: ours 66-71 sits inside the','  originals 51-78; the difference is SHAPE, not depth.',
       '- 58a6821a is reclined and seen from below (deepest).']
for j,l in enumerate(notes): text(d,(lx,90+len(curves)*26+20+j*19),l,sz=13,bold=(j==0))
im.save('sheet4_undercurve_overlay_HH333.png'); print(im.size)
