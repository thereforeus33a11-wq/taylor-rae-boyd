# Build spec/crops_before.png: x6 crops of every piercing on the canon front, labelled.
# Reads the canon only; writes only under piercing_detail/spec/.
import sys
from PIL import Image, ImageDraw, ImageFont
BASE='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
SRC=BASE+'/him/him_front_Apose.png'
OUT=BASE+'/piercing_detail/spec/crops_before.png'
im=Image.open(SRC).convert('RGB')
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
fT,fB,fS=F(22,True),F(14,True),F(13)
BG=(30,28,32); FG=(235,232,236); DIM=(170,165,172); ACC=(255,196,90)

# (num, title, crop box, marker centre, lines)
P=[
 (1,'Septum ring  (centre)',(816,416,860,450),(838,434),
  ['silver horseshoe, 28 x 20 px, tube 5-6 px','centre (838,434); 8 px above upper lip',
   'now: white core stripe between two black','lines; tips = small dark dots; reads flat']),
 (2,'Brow barbell (his L, img-right)',(907,300,935,338),(920,319),
  ['2 black balls ~6 px, 14 px apart (vertical)','top (920,312)  bottom (921,326)',
   'now: two black dots, faint grey centre,','no bar, no entry dimple, pale halo']),
 (3,'Vampire bite (his R, img-left)',(811,456,837,482),(823,472),
  ['black ball stud ~5-6 px at (823,472)','1-2 px under lower lip, 4 px inside corner',
   'now: flat black dot, dim centre sheen,','pale 1-px halo, no shadow']),
 (4,'Vampire bite (his L, img-right)',(844,453,870,479),(857,469),
  ['black ball stud ~6 px at (857,469)','1-2 px under lower lip, 6 px inside corner',
   'now: black dot with small grey glint','at centre-top, pale halo, no shadow']),
 (5,'Upper helix ball (his L)',(988,347,1014,373),(1001,361),
  ['black ball ~8-9 px at (1001,361)','top-outer rim; short pale post at its left',
   'now: best of the black pieces: white','glint at top; still no contact shadow']),
 (6,'Mid helix hoop  (his L)',(980,372,1012,402),(996,387),
  ['small silver hoop, edge-on, 18 x 22 px box','through rim at (996,387), ~7 px past outline',
   'now: dark chrome bar, white stripe,','black outline; ok but flat tube']),
 (7,'Lobe hoop  (his L)',(944,404,978,448),(960,429),
  ['thick silver hoop ~16 x 23 px, tube 5-6 px','through lobe, C-shape, back half hidden',
   'now: gunmetal body + one white stripe;','no inner-edge dark, no skin entry']),
 (8,'Rim hoop (his R, img-left)',(678,396,708,428),(693,412),
  ['small silver hoop, edge-on, ~13 x 14 px','outer rim mid-ear (693,412), half past edge',
   'now: banded short bar (dark/white/dark);','reads as a stub, not a ring']),
 (9,'Lobe hoop (his R, img-left)',(714,428,750,464),(732,449),
  ['thick silver hoop ~18 x 24 px, tube 5-6 px','through lobe at (732,449)',
   'now: dark chrome, white stripe on left','inner arc; no contact shadow on lobe']),
 (10,'Navel barbell + skull  (centre)',(796,958,882,1014),(838,984),
  ['horizontal bar ~2 px, 75 px end to end (802-876)','balls ~12 px at (809,983) and (868,985)',
   'skull ~33 x 38 px at (837,984): 2 black eye ovals, nose, 4 teeth','now: cranium has a soft grey gradient + upper-left glint; eye sockets',
   'flat black; balls have a top glint; soft pink shadow under skull']),
]
Z=6
tiles=[]
for n,title,b,c,lines in P:
    w,h=b[2]-b[0],b[3]-b[1]
    t=im.crop(b).resize((w*Z,h*Z),Image.LANCZOS)
    d=ImageDraw.Draw(t)
    # 5 px scale bar
    d.rectangle((6,t.height-12,6+5*Z,t.height-8),fill=(255,255,255),outline=(0,0,0))
    # 1x and 2x insets (actual size / phone-plate scale)
    i1=im.crop(b); i2=i1.resize((w*2,h*2),Image.LANCZOS)
    tiles.append((n,title,t,i1,i2,lines))

W=1580; pad=14
# --- overview row ---
ov_box=(668,288,1032,484); ov=im.crop(ov_box).resize(((ov_box[2]-ov_box[0])*2,(ov_box[3]-ov_box[1])*2),Image.LANCZOS)
nv_box=(760,936,916,1036); nv=im.crop(nv_box).resize(((nv_box[2]-nv_box[0])*2,(nv_box[3]-nv_box[1])*2),Image.LANCZOS)
def mark(img,box,num,c,r=17,off=(26,-26)):
    d=ImageDraw.Draw(img)
    x=(c[0]-box[0])*2; y=(c[1]-box[1])*2
    lx,ly=x+off[0],y+off[1]
    d.line((x,y,lx,ly),fill=ACC,width=2)
    d.ellipse((lx-11,ly-11,lx+11,ly+11),fill=(20,20,20),outline=ACC,width=2)
    s=str(num); tw=d.textlength(s,font=fB); d.text((lx-tw/2,ly-9),s,fill=ACC,font=fB)
offs={1:(-40,10),2:(30,-20),3:(-44,-6),4:(44,-8),5:(34,-20),6:(36,0),7:(-30,30),8:(-30,-24),9:(-26,30)}
for n,title,b,c,lines in P[:9]: mark(ov,ov_box,n,c,off=offs[n])
mark(nv,nv_box,10,(838,984),off=(0,-70))

# --- layout tiles ---
cellw=306; lab_h=16*5+24
rows=[[1,2,3,4],[5,6,7,8],[9,10]]
tmap={t[0]:t for t in tiles}
def tile_h(row): return max(tmap[n][2].height for n in row)
H=60+ov.height+40
for r in rows: H+=tile_h(r)+lab_h+pad*2
H+=150
S=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(S)
d.text((pad,14),'Taylor Rae Boyd - piercings on the canon front, BEFORE (x6 crops; insets: 1x and 2x actual size)',fill=FG,font=fT)
y=56
S.paste(ov,(pad,y)); S.paste(nv,(pad+ov.width+20,y))
tx=pad+ov.width+20; ty=y+nv.height+14
for i,s in enumerate(['Overview at 2x (phone face-plate scale).','Image-left = HIS RIGHT.  Image-right = HIS LEFT.',
    'Canon light: soft key from the front and above,','a little from image-left (his right): glints sit',
    'at ~11 o\'clock on the balls, the septum stripe is','brightest on its left arm, pale rim light on the',
    'image-left body contours. Shadows fall down and','slightly to image-right.']):
    d.text((tx,ty+i*18),s,fill=DIM if i else FG,font=fS)
y+=ov.height+40
for r in rows:
    th=tile_h(r); x=pad
    for n in r:
        _,title,t,i1,i2,lines=tmap[n]
        cw=max(cellw,t.width+i2.width+24)
        S.paste(t,(x,y))
        d.rectangle((x-1,y-1,x+t.width,y+t.height),outline=(80,78,84))
        ix=x+t.width+8
        S.paste(i2,(ix,y)); d.text((ix,y+i2.height+2),'2x',fill=DIM,font=fS)
        S.paste(i1,(ix,y+i2.height+20)); d.text((ix,y+i2.height+22+i1.height),'1x',fill=DIM,font=fS)
        ly=y+th+8
        d.text((x,ly),'#%d  %s'%(n,title),fill=ACC,font=fB)
        for k,s in enumerate(lines): d.text((x,ly+20+k*16),s,fill=FG if k<2 else DIM,font=fS)
        x+=cw+pad
    y+=th+lab_h+pad*2
d.text((pad,y),'Coordinates are canon pixels (1664 x 2496). Scale bar in each tile = 5 canon px. Measured by pixel sampling; sizes are half-coverage, outline included.',fill=DIM,font=fS)
S=S.crop((0,0,W,y+30))
S.save(OUT,optimize=True)
print(OUT,S.size)
