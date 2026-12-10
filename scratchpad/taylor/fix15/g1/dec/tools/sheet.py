# crown-aligned check sheet of the G1 decision targets (reads frozen inputs only)
import json, sys
from PIL import Image, ImageDraw
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
D=json.load(open(sys.argv[1])); out=sys.argv[2]
CROWN=D['v14_crown_y']; SC=0.42; TOP=40; PADL=330
X={'front':(430,1180),'back':(380,1280),'herleft':(600,1160)}
cols=[]
for k in ['bare','clothed']:
    for v in ['front','back','herleft']:
        im=Image.open(f'{B}{v}/{k}_v14clean.png').convert('RGB')
        c=CROWN[v]; x0,x1=X[v]
        t=im.crop((x0,c-60,x1,c+2360)); t=t.resize((int(t.width*SC),int(t.height*SC)),Image.LANCZOS)
        cols.append((f'{v} {k}',v,t))
W=PADL+sum(t.width+8 for _,_,t in cols); H=TOP+int(2420*SC)+60
S=Image.new('RGB',(W,H),(240,240,240)); d=ImageDraw.Draw(S)
xs=[]; x=PADL
for name,v,t in cols:
    S.paste(t,(x,TOP)); d.text((x+4,TOP-30),name,fill=(0,0,0)); xs.append((x,x+t.width,v)); x+=t.width+8
pal=[(200,0,0),(0,130,130),(170,100,0),(120,80,0),(150,0,150),(200,0,120),(0,120,0),(0,0,170),(0,90,60),(90,140,0),(0,100,0),(110,90,0),(140,60,0),(60,60,160),(150,0,200),(120,0,60),(200,40,120),(0,70,200),(0,110,200),(80,80,80),(100,60,20),(130,70,30),(0,0,0)]
for i,r in enumerate(D['rows']):
    col=pal[i%len(pal)]
    yy=TOP+int((60+r['target_below_crown'])*SC)
    for xx in range(PADL,W,8): d.line([(xx,yy),(xx+4,yy)],fill=col)
    lab=f"{r['landmark'][:38]} {r['target_below_crown']} {r['HH']:.2f}HH h{r['h']}"
    d.text((4,yy-6),lab,fill=col)
    for (a,b,v) in xs:
        vv=r['views'].get(v)
        if not vv: continue
        yn=TOP+int((60+vv['now_below_crown'])*SC)
        d.line([(a,yn),(a+14,yn)],fill=col,width=2)
        if abs(vv['move_px_own'])>0:
            d.line([(a+7,yn),(a+7,yy)],fill=col,width=1); d.ellipse([(a+4,yy-3),(a+10,yy+3)],outline=col)
            d.text((a+16,yn-6),f"{vv['move_px_own']:+.0f}",fill=col)
d.text((4,H-40),'G1 decision (synthesis). Crown-aligned v14 inputs, x0.42. Dashed = targets (px below crown, 1 HH = 333). Tick = v14 now; line+circle = planned move (own px).',fill=(0,0,0))
d.text((4,H-24),'Garment rows read on the clothed images, anatomy on the bare. Secondary rows (patella centre, calf, narrowest ankle) are checks, not hard targets.',fill=(0,0,0))
S.save(out); print(S.size)
