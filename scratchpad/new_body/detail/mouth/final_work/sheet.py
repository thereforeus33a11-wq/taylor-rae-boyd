# Owner sheet: mouth Now / MA / MB at 4x, then three faces at portrait size, all on T8_E2 (E2 eyes). No refs used.
from PIL import Image, ImageDraw, ImageFont
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
M=D+'mouth/'
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
BG=(24,24,26); FG=(235,235,235); SUB=(200,170,160)
W=2400; G=20
op=lambda p: Image.open(p).convert('RGB')
ims=[op(D+'v4/T8_E2.png'),op(M+'final_E2_MA.png'),op(M+'final_E2_MB.png')]
labels=['Now','MA · more detail','MB · more detail + his smirk']
mb=(840,396,1060,482)   # around the mouth, nose tip to chin
S=4
rows=[im.crop(mb).resize(((mb[2]-mb[0])*S,(mb[3]-mb[1])*S),Image.LANCZOS) for im in ims]
fw=(W-4*G)//3
fb=(810,150,1170,530)
faces=[im.crop(fb).resize((fw,round(fw*(fb[3]-fb[1])/(fb[2]-fb[0]))),Image.LANCZOS) for im in ims]
H=G+60+sum(56+r.height+G for r in rows)+60+faces[0].height+70
c=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(c); y=G
d.text((G,y),'His mouth: three options at 4x (same E2 eyes, same T8 skin)',font=F(40),fill=FG); y+=60
for l,r in zip(labels,rows):
    d.text((G,y),l,font=F(40),fill=SUB); y+=56; c.paste(r,((W-r.width)//2,y)); y+=r.height+G
d.text((G,y),'Faces at portrait size (only the mouth differs)',font=F(34),fill=SUB); y+=60
for i,(f,l) in enumerate(zip(faces,labels)):
    x=G+i*(fw+G); c.paste(f,(x,y)); d.text((x,y+f.height+10),l,font=F(30),fill=FG)
y+=faces[0].height+60
c=c.crop((0,0,W,y)); c.save(M+'mouth_options.jpg',quality=92); print(c.size)
# look views
c.resize((W//3,y//3),Image.LANCZOS).save('look_sheet_small.png')
c.crop((0,0,W,1500)).save('look_sheet_top.png'); c.crop((0,y-faces[0].height-140,W,y)).save('look_sheet_faces.png')
