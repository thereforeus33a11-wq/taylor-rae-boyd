import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from draw import F
from PIL import Image, ImageDraw
from data import U
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
OUT=sys.argv[1]
W,H=430,300; NY=110
# (label, file, centre_x, near_nipple_y, scale, levels dict raw px y: nipple, hem_top, hem_bot, fold)
cols=[('ours v16 clothed (rejected)',T+'fix16/chest/clothed_v16chest_shade0.png',800,579,1.0,dict(N=579,ht=605,hb=618,fold=650)),
      ('ours v14 clothed',T+'fix14/front/clothed_v14.png',800,579,1.0,dict(N=579,ht=600,hb=613,fold=645)),
      ('A 58a6821a  x0.994 (HH 335)',U+'58a6821a-image.png',697,505,333/335,dict(N=505,ht=515,hb=527,fold=582)),
      ('B 6df88b20  x1.211 (HH 275)',U+'6df88b20-image.png',582,498.5,333/275,dict(N=498.5,ht=514,hb=523.5,fold=550)),
      ('S strip  x0.876 (HH ~380 est.)',U+'6df88b20-image.png',740,39,333/380,dict(N=39,ht=56,hb=70,fold=102))]
sheet=Image.new('RGB',(len(cols)*(W+12),H+180),(255,255,255)); d=ImageDraw.Draw(sheet,'RGBA')
for i,(lab,fn,cx,ny,s,lv) in enumerate(cols):
    im=Image.open(fn).convert('RGB')
    if lab.startswith('S strip'):
        g=Image.new('RGB',im.size,(215,215,215)); g.paste(im.crop((0,0,im.width,129)),(0,0)); im=g
    w,h=W/s,H/s; x0=cx-w/2; y0=ny-NY/s
    box=(int(round(x0)),int(round(y0)),int(round(x0+w)),int(round(y0+h)))
    c=Image.new('RGB',(box[2]-box[0],box[3]-box[1]),(255,255,255))
    c.paste(im.crop((max(0,box[0]),max(0,box[1]),box[2],box[3])),(max(0,-box[0]),max(0,-box[1])))
    c=c.resize((W,H),Image.LANCZOS)
    ox=i*(W+12); sheet.paste(c,(ox,40))
    dd=ImageDraw.Draw(sheet,'RGBA')
    def Y(y): return 40+NY+(y-ny)*s
    for key,col in (('N',(0,160,0)),('ht',(0,170,255)),('hb',(0,60,220)),('fold',(220,0,180))):
        yy=Y(lv[key]); dd.line([(ox,yy),(ox+W,yy)],fill=col+(200,),width=1)
        dd.text((ox+W-4,yy-2),{'N':'nipple','ht':'hem top','hb':'hem bot','fold':'fold'}[key],fill=col,font=F(11,True),anchor='rb',stroke_width=2,stroke_fill=(255,255,255))
    dd.text((ox+4,10),lab,fill=(0,0,0),font=F(15,True))
    k=s
    t1=f"nipple->hem top {(lv['ht']-lv['N'])*k:.0f}"
    t2=f"exposed {(lv['fold']-lv['hb'])*k:.0f}  ({(lv['fold']-lv['hb'])/(lv['fold']-lv['N'])*100:.0f}% of N->fold)"
    t3=f"nipple->fold {(lv['fold']-lv['N'])*k:.0f}"
    for j,t in enumerate((t1,t3,t2)):
        dd.text((ox+4,H+48+j*20),t,fill=(0,0,0),font=F(14))
d.text((6,H+114),'S: grey = outside the strip panel (below y 128). All columns scaled to HH 333 px and aligned on the near nipple (y=110 in each column). Numbers are px at HH 333.',fill=(0,0,0),font=F(14,True))
d.text((6,H+138),'Ours: v16 hem top 26 px under the nipple (originals 10-19). Our under-curves stop ~27 px under the hem at their medial ends, so no sternum gap reads (originals: the medial ends meet the hem; gap 30-56 px).',fill=(120,0,0),font=F(14))
sheet.save(OUT); print(sheet.size)
