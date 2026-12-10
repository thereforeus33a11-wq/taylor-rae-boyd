import sys, json; sys.path.insert(0,'.')
import numpy as np
from draw import *
from R_data import R
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/'
hem=json.load(open('../work/R_hemtrace.json'))
box=(150,0,630,152); S=3
raw=Crop('12798f63-image.png',box,S)
c=Crop('12798f63-image.png',box,S)
YEL=(255,230,0,255); CY=(0,255,255,255); MAG=(255,60,255,255); GRN=(60,255,90,255); RED=(255,50,50,255); ORG=(255,150,0,255); WHT=(255,255,255,255)
# hem top / bottom / pale end
c.line([(h[0],h[1]) for h in hem if h[0]>=200 and h[1]>0],YEL,3)
c.line([(h[0],h[2]) for h in hem if h[0]>=200],ORG,3)
pal=np.array([(h[0],h[3][1]) for h in hem if h[3] and h[3][1]-h[3][0]>2 and 262<=h[0]<=368],float)
pp=np.polyfit(pal[:,0],pal[:,1],2); xs=np.arange(262,369,4)
c.line([(x,np.polyval(pp,x)) for x in xs],(255,255,255,230),3,dash=8)
# under-curves
un=R['under_near']; a=[p for p in un if p[0]<=318]; b=[p for p in un if p[0]>=338]
c.line(a,MAG,4); c.line(b,MAG,4); c.line([a[-1],b[0]],MAG,2,dash=6)
c.line(R['under_far'],MAG,4)
# bumps
for k,col in [('N',GRN),('ball_lat',CY),('ball_med',CY)]:
    cx,cy,w,h=R[k]; c.box_((cx,cy),w,h,outline=col,width=3); c.dot((cx,cy),5,fill=col[:3])
# ends
for k in ['near_medial_end','near_lateral_end','far_medial_end','far_lateral_end']:
    c.dot(R[k],7,fill=(255,60,255))
# midline
m=R['midline_hem']; c.line([(m[0]-6,m[1]-22),(m[0]+12,m[1]+60)],(255,255,255,230),2,dash=6)
# nipple column perpendicular (hem ref -17 deg) : direction n=(0.292,0.956)
N=np.array(R['N'][:2],float); n=np.array([0.2924,0.9563]); d=np.array([0.9563,-0.2924])
P=lambda v: tuple(N+n*v)
c.line([P(0),P(100)],(255,255,255,255),2)
for v,lab,col in [(0,'nipple centre',GRN),(40.0,'hem top ink  +40',YEL),(56.5,'hem bottom ink  +56.5',ORG),(67,'pale strip end  +67',WHT),(95.4,'fold ink  +95.4',MAG)]:
    p=P(v); q1=tuple(np.array(p)-d*9); q2=tuple(np.array(p)+d*9); c.line([q1,q2],col,4)
# labels for ladder placed to the left
for i,v in enumerate([0,40.0,56.5,67,95.4]):
    p=P(v); c.text(p,str(i+1),18,bold=True,anchor='rm',off=(-30,0),fill=(255,255,120))
# gap
me=R['near_medial_end']; fm=R['far_medial_end']
c.line([me,fm],(0,255,255,255),3)
c.text(((me[0]+fm[0])/2,(me[1]+fm[1])/2+8),'gap 130 px (medial end to medial end)',17,anchor='ma',off=(0,6))
# chord
le=R['near_lateral_end']; c.line([le,me],(255,255,255,180),2,dash=10)
c.text((300,140),'near-breast chord 178 px (lateral end open)',17,anchor='ma')
c.text(R['far_lateral_end'],'far breast under-curve',16,anchor='ra',off=(-4,14))
c.text((318,108),'lost line',15,anchor='ma',off=(0,4),fill=(255,200,255))
c.text(m,'midline (est. ±15)',15,anchor='la',off=(10,40))
c.text((237,45),'ball',15,anchor='rm',off=(-40,0))
c.text((317,21),'ball',15,anchor='la',off=(34,0))
H=header(c.im.width,['R = 12798f63 (= 24536e9f, c3531d4f; = 33a7fbe2 top-left panel at higher res)',
  'Bust crop x150-630, y0-152, shown 3x (top: as drawn; bottom: annotated). Her right breast is the near one (image left).',
  'Yellow = hem top ink, orange = hem bottom ink, dashed white = pale-strip end, magenta = under-curve ink (dashed where the line is lost),',
  'green box = nipple bump, cyan boxes = barbell balls, cyan bar = gap. Ladder = perpendicular to the hem reference (-17 deg), px raw.'],size=22)
leg=header(c.im.width,['Ladder along the nipple column (perpendicular to the hem reference, raw px below the nipple-bump centre):',
  '1 nipple bump centre (276,26) = 0    2 hem top ink = +40.0    3 hem bottom ink = +56.5    4 pale-strip end = +67    5 under-curve ink = +95.4',
  'Hem band 16.4 px (perp.); exposed below the hem 38.9 px = 0.41 of nipple-to-fold; pale strip 10.5 px; lowest under-curve point (290,122), 15 px lateral of the nipple.',
  'Read: the hem is a straight diagonal bridge that curves down only lateral of the nipple. The near under-curve climbs into the hem bottom ink medially,',
  'but fades out 14 px below the hem laterally (open). Far breast: only a thin straight medial-lower sliver. The three bumps sit 22-33 px above the hem top.'],size=20)
out=stack([H,raw.im,c.im,leg])
out.save(OUT+'sheet_R1_12798f63_bust_annotated.png'); print(out.size)
