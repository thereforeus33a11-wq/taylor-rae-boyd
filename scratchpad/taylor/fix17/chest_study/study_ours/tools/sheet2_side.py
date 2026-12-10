import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'tools'); from draw import *
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
C=json.load(open('work/computed_side.json'))
A3=json.load(open(P+'fix17/chest_study/study_three_quarter/work/landmarks.json'))['A']
BOX=(600,470,830,790); S=2
tw,th=(BOX[2]-BOX[0])*S,(BOX[3]-BOX[1])*S
def X(x): return (x-BOX[0])*S+1
def Y(y): return (y-BOX[1])*S+1
panels=[('herleft','clothed','fix14/herleft/clothed_v14.png',False),('herleft','bare','fix14/herleft/bare_v14.png',False),
        ('herright','clothed','fix14/herright/clothed_v14a.png',True),('herright','bare','fix14/herright/bare_v14a.png',True)]
sheet=Image.new('RGB',(4*tw+3*16+20,th+330),'white'); sd=ImageDraw.Draw(sheet)
text(sd,(12,8),'OUR PROFILES measured the originals way (2x, crop x 600-830, y 470-790; HH 334; herright mirrored u = 1663 - x so both face left)',sz=19,bold=True)
text(sd,(12,34),'blue = apex line; green = belly front line (x 661); orange = chord breast top (727,530) to fold (677,645) and projection; red = hem top/bottom; dashed purple = original 3q far-breast silhouette (9a2d88df, ~18 deg turn, NOT a true profile) at HH 333, apex-aligned',sz=13)
s3=333/404.0
for i,(side,kind,f,mir) in enumerate(panels):
    im=Image.open(P+f).convert('RGB')
    if mir: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.crop(BOX).resize((tw,th),Image.NEAREST); d=ImageDraw.Draw(im); r=C[side]
    nx,ny=r['nipple']; apx=r['apex_most_forward'][0]
    d.line([(X(apx),Y(520)),(X(apx),Y(790))],fill=(0,90,255),width=1)
    d.line([(X(661),Y(650)),(X(661),Y(790))],fill=(0,160,0),width=2)
    tx,ty=r['breast_top_used']; fx,fy=r['fold_front']
    d.line([(X(tx),Y(ty)),(X(fx),Y(fy))],fill=(255,140,0),width=2)
    cx=tx+(fx-tx)*(ny-ty)/(fy-ty)
    d.line([(X(cx),Y(ny)),(X(nx-4),Y(ny))],fill=(255,140,0),width=2)
    dot(d,(X(tx),Y(ty)),5,(255,140,0)); dot(d,(X(fx),Y(fy)),5,(255,140,0)); dot(d,(X(nx),Y(ny)),4,(255,255,255))
    text(d,(X(cx)-10,Y(ny)-22),f"proj {r['projection_horizontal_from_top_fold_chord_at_nipple_row']:.0f} (chord)",sz=13,fill=(200,90,0),bg=(255,255,255))
    text(d,(X(661)+6,Y(740)),f"belly x 661 is\n{-r['projection_beyond_belly_line']} px IN FRONT\nof the apex",sz=13,fill=(0,120,0),bg=(255,255,255))
    text(d,(X(682),Y(660)),f"ribs below fold x 673-675\n-> apex only {r['projection_beyond_ribs_below_fold']} px ahead",sz=12,fill=(0,0,0),bg=(255,255,255))
    text(d,(X(tx)+6,Y(ty)-18),f"top ~530 (soft)",sz=12,fill=(200,90,0),bg=(255,255,255))
    text(d,(X(fx)+8,Y(fy)-4),f"fold 645",sz=12,fill=(200,90,0),bg=(255,255,255))
    text(d,(X(nx)+10,Y(ny)-8),f"N {ny} = {r['crown_to_nipple_HH']:.2f} HH",sz=12,fill=(0,0,0),bg=(255,255,255))
    text(d,(4,4),f"upper slope {r['upper_slope_angle_from_vertical_deg']:.0f} deg from vertical; N at {r['nipple_height_above_fold_fraction']:.2f} of top-fold height",sz=12,bg=(255,255,255))
    text(d,(4,22),f"lower pole tucks {r['lower_pole_tuck_apex_to_fold']['dx']} px over {r['lower_pole_tuck_apex_to_fold']['dy']} (apex->fold)",sz=12,bg=(255,255,255))
    if kind=='clothed':
        ht=r['hem_top_at_front']; hb=r['hem_bot_at_front_x664_680']
        d.line([(X(650),Y(ht)),(X(700),Y(ht))],fill=(255,0,0),width=1); d.line([(X(650),Y(hb)),(X(700),Y(hb))],fill=(255,0,0),width=1)
        tipx=r['hem_tip_front_x'][0]
        text(d,(X(600)+2,Y(ht)-6),f"hem top {ht}\n(N+{ht-ny})",sz=12,fill=(200,0,0),bg=(255,255,255))
        text(d,(X(600)+2,Y(hb)+14),f"hem bot {hb}\n(N+{hb-ny})",sz=12,fill=(200,0,0),bg=(255,255,255))
        d.line([(X(tipx),Y(608)),(X(606),Y(566))],fill=(200,0,0),width=1)
        text(d,(X(600)+2,Y(548)),f"hem tip x {tipx}: {r['hem_tip_vs_bare_apex_px_positive_is_in_front']} px\nIN FRONT of bare apex",sz=12,fill=(200,0,0),bg=(255,255,255))
        text(d,(X(700),Y(630)),f"exposed {r['exposed_below_hem_at_front']}",sz=12,fill=(0,90,200),bg=(255,255,255))
    else:
        # overlay A3q far silhouette
        ax,ay=1701,772
        pts=[(663+s3*(x-ax),576+s3*(y-ay)) for x,y in A3['far_sil_upper']+A3['far_curve']]
        pp=[(X(x),Y(y)) for x,y in pts]
        for a,b in zip(pp[:-1],pp[1:]): dashed(d,a,b,(150,0,200),width=3,dash=5,gap=3)
        fl=[(663+s3*(x-ax),576+s3*(y-ay)) for x,y in A3['flank_far']]
        for a,b in zip(fl[:-1],fl[1:]): dashed(d,(X(a[0]),Y(a[1])),(X(b[0]),Y(b[1])),(150,0,200),width=3)
        hy=576+s3*(782-ay); hb=576+s3*(795-ay)
        text(d,(X(682),Y(700)),"purple: 3q original far breast\n(round globe, lower pole\ntucks ~25 px back to the fold)",sz=12,fill=(120,0,170),bg=(255,255,255))
    ox=10+i*(tw+16)
    text(sd,(ox,62),f"{side} v14{'a' if side=='herright' else ''} {kind.upper()}" + (' (mirrored)' if mir else ''),sz=16,bold=True)
    sheet.paste(im,(ox,86))
y0=86+th+10
L=C['herleft']; R=C['herright']
rows=[('','herleft','herright (mirrored)','originals (3q study predictions; near-front)'),
('crown -> nipple','1.46 HH (576)','1.44 HH (570)','1.50-1.54 HH (B3q, G1); G1 moves our profile bust +14.5 px'),
('breast top -> fold / nipple -> fold','115 (0.34 HH) / 69','115 / 75','3q A far 104 @333 (low conf) / 70-78'),
('upper-pole fraction / nipple height in breast','0.40 / 0.60','0.35 / 0.65','0.29-0.38 (3q far silhouette); 0.23-0.24 (near-front, low conf)'),
('upper slope, degrees from vertical','54','57','34 (3q A far silhouette: 41 out over 60 down)'),
('projection: chord / beyond ribs below fold / beyond belly','44 / 10 / -2','45 / 11 / -1','43-70 (mid 55) predicted; far breast bulges past the flank in every 3q panel'),
('lower pole: tuck from hem bottom to fold','9 px over 34','14 px over 32','21-26 px over ~40 @333 (3q A: 25-32 raw over 49), full convex curve'),
('hem top / bottom below nipple (front)','20 / 35','26 / 43','13-23 / 26-35 (3q); near-front top 10-19'),
('hem front end vs apex','9 px IN FRONT (flares out)','8 px in front','6-9 px BEHIND the apex line (shirt pulled under the apex)'),
('exposed below hem at front','34 (0.49 of N-fold)','32 (0.43)','42-44 tall, 0.51-0.63 of N-fold')]
cw=[470,280,280,800]
for j,row in enumerate(rows):
    x=12
    for c,cell in enumerate(row):
        text(sd,(x,y0+j*18),cell,sz=13,bold=(j==0 or c==0)); x+=cw[c]
sheet.save('sheet2_side_ours_annotated.png'); print(sheet.size)
