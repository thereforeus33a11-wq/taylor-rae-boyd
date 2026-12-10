import sys, json; sys.path.insert(0,'.')
import numpy as np
from PIL import Image, ImageDraw
from draw import *
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/'
C=json.load(open('../work/compare.json'))
cols={'R 12798f63':(255,60,255),'A 58a6821a':(255,170,0),'B 6df88b20':(80,200,255),'S 7570699c':(120,255,120),'TR 9a2d88df near':(255,255,255)}
W,Hh=1440,600; sc=380; ox=620; oy=60
im=Image.new('RGB',(W,Hh),(24,24,24)); d=ImageDraw.Draw(im,'RGBA')
X=lambda u: ox+u*sc; Y=lambda v: oy+v*sc
# grid
for u in np.arange(-1.5,2.01,0.25):
    d.line([(X(u),Y(-0.1)),(X(u),Y(1.35))],fill=(70,70,70) if u%1 else (120,120,120),width=1)
    if abs(u*4-round(u*4))<1e-6 and u%0.5==0: d.text((X(u)-12,Y(1.3)),'%+.1f'%u,font=F(15),fill=(200,200,200))
for v in np.arange(0,1.31,0.25):
    d.line([(X(-1.6),Y(v)),(X(2.0),Y(v))],fill=(70,70,70),width=1); d.text((X(-1.6)+4,Y(v)-18),'%.2f'%v,font=F(15),fill=(200,200,200))
d.ellipse([X(0)-7,Y(0)-7,X(0)+7,Y(0)+7],fill=(60,255,90),outline=(0,0,0))
d.text((X(0)+10,Y(0)-22),'nipple (0,0)',font=F(16,True),fill=(60,255,90))
for i,(k,v) in enumerate(C.items()):
    col=cols[k]; pts=[(X(u),Y(w)) for u,w in v['norm_curve']]
    d.line(pts,fill=col+(255,),width=4 if k.startswith('R') else 3,joint='curve')
    ht,hb=v['hem_levels']; x0=X(-0.25)+i*0; 
    d.line([(X(-0.55+0.11*i),Y(ht)),(X(-0.47+0.11*i),Y(ht))],fill=col,width=4)
    d.line([(X(-0.55+0.11*i),Y(hb)),(X(-0.47+0.11*i),Y(hb))],fill=col,width=4)
    d.line([(X(-0.51+0.11*i),Y(ht)),(X(-0.51+0.11*i),Y(hb))],fill=col+(150,),width=2)
txt(d,(X(-0.6),Y(0.66)),'I-bars: hem band at the nipple column',15,anchor='la')
txt(d,(X(-0.6),Y(0.70)),'(top ink / bottom ink), one per panel',15,anchor='la')
txt(d,(X(1.95),Y(-0.08)),'medial  ->',17,anchor='ra',bold=True)
txt(d,(X(-1.55),Y(-0.08)),'<-  lateral',17,anchor='la',bold=True)
# legend
for i,(k,col) in enumerate(cols.items()):
    v=C[k]; y=Y(0.62)+i*28
    d.line([(X(1.0),y+10),(X(1.15),y+10)],fill=col,width=4)
    d.text((X(1.18),y),k,font=F(17,True),fill=col)
H=header(W,['Under-curve shape of 5 independent drawings in nipple-to-fold units (NF)',
 'NF = nipple centre to under-curve ink, at the nipple column. Hem horizontal, medial to the right, same scale for all.',
 'R: 12798f63 (this study). A, B: study_near_front data.py. S (= 7570699c) and TR near breast: study_three_quarter landmarks.json.'],size=21)
# ratio table
rows=[('ratio (dimensionless)','R','A','B','S','TR near','method')]
def f(x,n=2): return ('%.'+str(n)+'f')%x
order=['R 12798f63','A 58a6821a','B 6df88b20','S 7570699c','TR 9a2d88df near']
def row(name,key,meth,fmt=lambda x:f(x),skip=()):
    rows.append((name,)+tuple('n/a' if k in skip else fmt(C[k][key]) for k in order)+(meth,))
row('hem top ink / NF','hem_top_frac','at nipple column')
row('exposed (hem bottom ink to fold) / NF','exposed_frac','at nipple column')
row('exposed / hem band','exposed_per_band','band = outer ink to outer ink')
row('nipple to hem top / hem band','nip_hem_per_band','')
row('lowest point offset / NF (+ = medial)','low_offset_frac','centre of points within 1 px of max',fmt=lambda x:'%+.2f'%x)
row('nipple along chord from medial end','nip_pos_from_medial','chord = visible end to end',skip=('B 6df88b20',))
row('depth below chord / half chord','depth_per_halfchord','roundness of the lune',skip=('B 6df88b20',))
extra=[('gap / (ball-to-ball spacing)','1.56','0.53*','1.21','1.24','1.10','*A yaw: lower bound'),
       ('bump bottom to hem top / band','1.56','0.00','0.70','0.30-0.44','0.83-1.03','nipple bump; R balls 1.34-2.0')]
rows+=extra
tim=Image.new('RGB',(W,48+32*len(rows)),(20,20,20)); dd=ImageDraw.Draw(tim)
cx=[10,450,560,660,760,890,1030]
for i,r in enumerate(rows):
    for j,v in enumerate(r):
        colr=(255,230,0) if i==0 else ((255,120,255) if j==1 else (255,255,255))
        dd.text((cx[j],12+32*i),str(v),font=F(17 if j<6 else 15,i==0 or j==1),fill=colr)
note=header(W,['Reading: the U shape below the nipple is the same in all five drawings (curves agree within ~0.1 NF).',
 'R (arms down, hands on belly, low camera) hangs the hem LOWER on the breast than every other panel:',
 'hem top at 0.42 NF (others 0.13-0.30), exposed 0.41 NF (others 0.51-0.71), 2.4 band widths of shirt between nipple and hem (others 0.8-1.9).',
 'In band units R exposes 2.37 bands, the same as the frontal B and S (2.37-2.64). R also has the widest gap: 1.56 ball spacings (others 1.10-1.24).',
 'R lateral end is open (fades 14 px under the hem), so its chord-based roundness (0.26) is low; the medial half matches TR and A.'],size=19)
out=stack([H,im,tim,note])
out.save(OUT+'sheet_C_cross_panel_undercurves_and_ratios.png'); print(out.size)
