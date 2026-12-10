from PIL import Image, ImageDraw, ImageFont
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
BG=(24,24,26); FG=(235,235,235)
W=2400; G=20; HALF=(W-3*G)//2
T5=Image.open(D+'../tall5/T5.png').convert('RGB'); E1=Image.open(D+'T6_E1.png').convert('RGB')
def fit(im,w,h=None):
    s=w/im.width
    if h and im.height*s>h: s=h/im.height
    return im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
rows=[]
def pair(title,box,maxh=None):
    a=fit(T5.crop(box),HALF,maxh); b=fit(E1.crop(box),HALF,maxh)
    return (title,a,b)
rows.append(pair('Full figure',(0,0,1936,2903),1700))
rows.append(pair('Face',(820,170,1150,500),1100))
rows.append(pair('Shoulder and arm (image left)',(500,590,880,1260),1250))
rows.append(pair('Abdomen',(680,960,1260,1230),900))
H=G; 
for t,a,b in rows: H+=60+max(a.height,b.height)+G
H+=60
c=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(c); y=G
d.text((G,y),'Before: T5',font=F(40),fill=FG); d.text((2*G+HALF,y),'After: T6_E1 (new skin/body detail + eyes E1)',font=F(40),fill=FG); y+=60
for t,a,b in rows:
    d.text((G,y),t,font=F(34),fill=(200,170,160)); y+=50
    xa=G+(HALF-a.width)//2; xb=2*G+HALF+(HALF-b.width)//2
    c.paste(a,(xa,y)); c.paste(b,(xb,y)); y+=max(a.height,b.height)+G+10
c=c.crop((0,0,W,y)); c.save(D+'detail_before_after.jpg',quality=92); print('ba',c.size)

# eyes sheet
heads=[Image.open(D+'E/t5_head4x.png').convert('RGB'),Image.open(D+'eyes_E1_head4x.png').convert('RGB'),Image.open(D+'eyes_E2_head4x.png').convert('RGB')]
labels=['Now','E1 · more detail','E2 · more detail + his look']
eb=((862-704)*4,(296-56)*4,(1068-704)*4,(372-56)*4)  # 1x x862-1068 y296-372
c2parts=[]
for h,l in zip(heads,labels):
    c2parts.append((l,fit(h.crop(eb),W-2*G)))
faces=[Image.open(D+p).convert('RGB').crop((810,150,1170,530)) for p in ['cand_A.png','T6_E1.png','T6_E2.png']]
fw=(W-4*G)//3; faces=[fit(f,fw) for f in faces]
flabels=['Now (eyes as T5)','E1 · more detail','E2 · more detail + his look']
H=G+sum(60+p.height+G for _,p in c2parts)+60+faces[0].height+80
c=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(c); y=G
for l,p in c2parts:
    d.text((G,y),l,font=F(40),fill=FG); y+=56; c.paste(p,(G,y)); y+=p.height+G
d.text((G,y),'Faces at portrait size (same skin pass under all three; only the eyes differ)',font=F(34),fill=(200,170,160)); y+=56
for i,(f,l) in enumerate(zip(faces,flabels)):
    x=G+i*(fw+G); c.paste(f,(x,y)); d.text((x,y+f.height+8),l,font=F(30),fill=FG)
y+=faces[0].height+56
c=c.crop((0,0,W,y)); c.save(D+'eyes_options.jpg',quality=92); print('eyes',c.size)
