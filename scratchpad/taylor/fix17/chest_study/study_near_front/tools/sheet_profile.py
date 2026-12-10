import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from draw import F
from PIL import Image, ImageDraw
from data import A,B,S
OUT=sys.argv[1]
ours_pts=[(846,644),(848,645),(852,647),(856,648),(860,649),(868,650),(880,650),(892,650),(900,649),(908,648),(912,646),(916,645),(920,643),(924,640),(928,630),(930,624)]
sets=[('A 58a6821a near (NS 170)',A['under_near'],(781,505),170,527,515,(230,0,150)),
      ('B 6df88b20 near (NS 138)',B['under_near'],(650.5,498.5),138,523.5,514,(0,140,220)),
      ('S strip right (NS 216)',S['under_R'],(849,39),216,70,56,(0,160,60)),
      ('ours v16 right breast (NS 182)',ours_pts,(891,579),182,618,605,(0,0,0))]
SC=700; X0=-0.62; Y0=-0.08; W=int(1.2*SC)+80; H=int(0.6*SC)+140
im=Image.new('RGB',(W+380,H),(255,255,255)); d=ImageDraw.Draw(im)
def P(x,y): return (40+(x-X0)*SC, 60+(y-Y0)*SC)
# grid
for gx in [i/10 for i in range(-6,6)]:
    d.line([P(gx,Y0),P(gx,0.5)],fill=(225,225,225)); d.text(P(gx,0.5),f'{gx:+.1f}',fill=(90,90,90),font=F(12),anchor='mt')
for gy in [i/10 for i in range(0,6)]:
    d.line([P(X0,gy),P(0.55,gy)],fill=(225,225,225)); d.text(P(X0,gy),f'{gy:.1f}',fill=(90,90,90),font=F(12),anchor='rm')
d.line([P(0,Y0),P(0,0.5)],fill=(150,150,150),width=1)
d.text(P(0,Y0),'nipple x',fill=(90,90,90),font=F(12),anchor='mb')
d.text((40,8),'Under-curve shapes, normalised by nipple spacing (NS). Origin = nipple centre; medial to the left; down = +.',fill=(0,0,0),font=F(16,True))
d.text((40,30),'Short horizontal ticks at x=0: hem top (thin) and hem bottom (thick) at the nipple column, same colour.',fill=(0,0,0),font=F(14))
for i,(lab,pts,N,NS,hb,ht,col) in enumerate(sets):
    q=[P((x-N[0])/NS,(y-N[1])/NS) for x,y in pts]
    d.line(q,fill=col,width=4 if i<3 else 3,joint='curve')
    for p in (q[0],):
        d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],outline=col,width=3)
    yb=P(0,(hb-N[1])/NS)[1]; yt=P(0,(ht-N[1])/NS)[1]; xx=P(0,0)[0]+i*16+8
    d.line([(xx-7,yb),(xx+7,yb)],fill=col,width=4); d.line([(xx-7,yt),(xx+7,yt)],fill=col,width=1)
d.ellipse([P(0,0)[0]-5,P(0,0)[1]-5,P(0,0)[0]+5,P(0,0)[1]+5],fill=(0,0,0))
lx=W+10; ly=70
for lab,pts,N,NS,hb,ht,col in sets:
    d.line([(lx,ly+8),(lx+40,ly+8)],fill=col,width=4); d.text((lx+48,ly),lab,fill=(0,0,0),font=F(14)); ly+=26
notes=['','Open circle = medial end of the curve.',
 'Originals: the medial end climbs to the hem',
 '(A, B, S): each breast is a closed round lower',
 'pole and the sternum shows between them.',
 'Ours: the medial end stops ~6 px above the',
 'bottom, so the two lower poles read as one',
 'band; only our lateral end climbs to the hem.',
 'Deepest point: originals 5-6.5 px medial of the',
 'nipple; ours 0 to +5 px (flat 868-896).',
 'Hem: originals sit 0.06-0.11 NS under the nipple;',
 'ours 0.14 NS.',
 'A is reclined and seen from below, so its lower',
 'pole is the deepest; S is the most frontal.']
for n in notes: d.text((lx,ly),n,fill=(0,0,0),font=F(14)); ly+=21
im.save(OUT); print(im.size)
