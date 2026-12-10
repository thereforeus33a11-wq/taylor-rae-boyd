import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'tools'); from draw import *
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
W='work/'
C=json.load(open(W+'computed_front.json'))['front']
T=json.load(open(W+'front_traces.json'))
FR={'v14_clothed':'fix14/front/clothed_v14.png','v16_clothed':'fix16/chest/clothed_v16chest_shade0.png',
    'v14_bare':'fix14/front/bare_v14.png','v16_bare':'fix16/chest/bare_v16chest.png'}
TITLE={'v14_clothed':'Front v14 CLOTHED','v16_clothed':'Front v16 CLOTHED (rejected)','v14_bare':'Front v14 BARE','v16_bare':'Front v16 BARE (rejected)'}
BOX=(620,510,985,680); S=2
tw,th=(BOX[2]-BOX[0])*S,(BOX[3]-BOX[1])*S
def X(x): return (x-BOX[0])*S
def Y(y): return (y-BOX[1])*S
sheet=Image.new('RGB',(2*tw+30,2*(th+40)+250),'white'); sd=ImageDraw.Draw(sheet)
text(sd,(12,8),'OUR FRONT CHEST measured the originals way (2x, crop x 620-985, y 510-680 of the 1696x2528 front; HH 331, NS 182)',sz=19,bold=True)
text(sd,(12,34),'red dashed = hem top/bottom ink edge (traced per column); cyan = under-curve ink (darkest px per column); yellow = lateral/medial ends; white dot = nipple; magenta = midline x 800',sz=14)
for i,k in enumerate(FR):
    im=Image.open(P+FR[k]).convert('RGB').crop(BOX).resize((tw,th),Image.NEAREST)
    d=ImageDraw.Draw(im); r=C[k]
    d.line([(X(800),0),(X(800),th)],fill=(255,0,255),width=1)
    if 'hem' in T[k]:
        h={int(x):v for x,v in T[k]['hem'].items()}
        for key in ('top','bot'):
            pts=[(X(x)+1,Y(h[x][key])+ (0 if key=='top' else 2)) for x in sorted(h) if 655<=x<=945]
            for a,b in zip(pts[::2],pts[1::2]): d.line([a,b],fill=(255,40,40),width=2)
    u={int(x):v for x,v in T[k]['under'].items()}
    lx,ly=r['undercurve_lateral_end']; mx,my=r['undercurve_medial_end']
    pts=[(X(x)+1,Y(u[x]['y'])+1) for x in range(min(lx,mx),max(lx,mx)+1) if x in u and abs(u[x]['y']-(u.get(x-1,u[x])['y']))<4]
    for p in pts: d.point(p,fill=(0,230,255))
    d.line(pts,fill=(0,230,255),width=2) if len(pts)>1 else None
    # mirror half
    pts2=[(X(1600-x)+1,Y(u[1600-x]['y'])+1) for x in range(min(lx,mx),max(lx,mx)+1) if (1600-x) in u]
    d.line(pts2,fill=(0,230,255),width=2) if len(pts2)>1 else None
    for nx in (709,891): dot(d,(X(nx)+1,Y(579)+1),4,(255,255,255))
    dot(d,(X(lx)+1,Y(ly)+1),5,(255,230,0)); dot(d,(X(mx)+1,Y(my)+1),5,(255,230,0))
    dot(d,(X(1600-mx)+1,Y(my)+1),5,(255,230,0))
    low=r['undercurve_lowest_y']
    # measurement lines on her right breast
    if 'hem' in T[k]:
        ht,hb=r['hem_top_at_nipple_y'],r['hem_bot_at_nipple_y']
        dim_v(d,X(700),Y(579),Y(ht),f"{ht-579}",(200,0,0),sz=14,side='l')
        dim_v(d,X(722),Y(hb)+2,Y(low)+1,f"exp {low-hb}",(0,90,200),sz=14)
        dim_v(d,X(760),Y(579),Y(low)+1,f"N-fold {low-579}",(0,0,0),sz=14)
        g=r['medial_end_to_hem_bottom_gap']
        dim_v(d,X(mx)+10,Y(r['medial_end_hem_bottom_y'])+2,Y(my),f"{g}",(150,100,0),sz=14)
        dim_h(d,X(mx)+1,X(1600-mx)+1,Y(my)+18,f"gap {2*(800-mx)}",(150,100,0),sz=14,above=False)
        dim_h(d,X(lx)+1,X(mx)+1,Y(low)+12,f"chord {mx-lx}",(0,120,0),sz=14,above=False)
        # hem path labels
        text(d,(X(735)-150,Y(r['hem_peak_top_y'])-52),f"hem peak y {r['hem_peak_top_y']} at x {r['hem_peak_x_range'][0]}-{r['hem_peak_x_range'][1]}",sz=13,fill=(200,0,0),bg=(255,255,255))
        text(d,(X(800)+8,Y(r['hem_centre_top_y'])-30),f"centre dip {r['hem_centre_dip_below_peak']}",sz=13,fill=(200,0,0),bg=(255,255,255))
        text(d,(X(640),Y(h[669]['top'])-46),f"falls {r['hem_fall_40px_lateral']} px\nin 40 px lateral",sz=13,fill=(200,0,0),bg=(255,255,255))
    else:
        dim_v(d,X(760),Y(579),Y(low)+1,f"N-fold {low-579}",(0,0,0),sz=14)
        dim_h(d,X(654),X(709),Y(560),f"lat {709-654}",(0,120,0),sz=13)
        dim_h(d,X(mx)+1,X(1600-mx)+1,Y(my)+18,f"ink gap {2*(800-mx)}",(150,100,0),sz=14,above=False)
        if k=='v14_bare':
            text(d,(X(758),Y(616)),"faint brown tail\nto x 776",sz=12,fill=(120,60,0),bg=(255,255,255))
    text(d,(6,th-24),f"flat bottom {r['flat_bottom_fraction_of_chord']:.0%} of chord | deepest x {r['deepest_x']:.0f} ({r['deepest_minus_nipple_x_medial_positive']:+.0f} medial of nipple) | medial rise {r['medial_rise_angle_deg_last10px']:.0f} deg",sz=13,bg=(255,255,255))
    ox=(i%2)*(tw+30); oy=70+(i//2)*(th+40)
    text(sd,(ox+4,oy),TITLE[k],sz=17,bold=True)
    sheet.paste(im,(ox,oy+24))
# summary table at bottom
y0=70+2*(th+40)+6
rows=[('','v14 clothed','v16 clothed','originals (near-front A/B/S; 3q A/B), @333'),
 ('nipple -> hem top ink','20','26','10-19 (A 10, S 15, B 19); 3q 15-23'),
 ('nipple -> fold (lowest under-curve)','66','71','55-77; 3q 51-78'),
 ('exposed below hem at the nipple column','32 (48% of N-fold)','32 (45%)','28-55 (51-71%); 3q 26-44 (51-63%)'),
 ('hem centre dip / fall 40 px lateral','7 / 19','8 / 13','S 2-4 / ~6-8; 3q 4-9 / 7-10'),
 ('medial end of under-curve vs hem bottom','14 px BELOW the hem','21 px BELOW','0: every medial end climbs to the hem'),
 ('gap between medial ends','48 (ink ends)','82','52-56 (B,S), 53-59 (3q); A 30 (yaw)'),
 ('visible lune chord','105','89','100-131'),
 ('flat bottom / depth over half-chord','43% / 0.30','61% / 0.26','25-27% (A,S), 54% (B) / 0.38-0.63'),
 ('under-curve ink','1 px, red-brown (47-85,9-45,0-33)','2 px neutral black (18,11,9)','1.5-3 px dark red-brown (42-76,7-21,2-6), tapered, lost once')]
cw=[420,330,330,640]
for j,row in enumerate(rows):
    x=12
    for c,cell in enumerate(row):
        text(sd,(x,y0+j*17),cell,sz=13,bold=(j==0 or c==0))
        x+=cw[c]
sheet.save('sheet1_front_ours_annotated.png')
print(sheet.size)
