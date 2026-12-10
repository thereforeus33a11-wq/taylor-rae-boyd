from PIL import Image, ImageDraw, ImageFont
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
V=D+'v3/'
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
BG=(24,24,26); FG=(235,235,235); SUB=(200,170,160)
W=2400; G=20; HALF=(W-3*G)//2
op=lambda p: Image.open(p).convert('RGB')
T5=op(D+'../tall5/T5.png'); A3=op(V+'cand_A3.png'); E1=op(V+'T7_E1.png'); E2=op(V+'T7_E2.png'); T6=op(D+'T6_E1.png')
def fit(im,w,h=None):
    s=w/im.width
    if h and im.height*s>h: s=h/im.height
    return im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
def two_col(left,right,hl,hr,rows,out):
    prs=[(t,fit(left.crop(b),HALF,m),fit(right.crop(b),HALF,m)) for t,b,m in rows]
    H=G+60+sum(50+max(a.height,b.height)+G+10 for _,a,b in prs)
    c=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(c); y=G
    d.text((G,y),hl,font=F(40),fill=FG); d.text((2*G+HALF,y),hr,font=F(40),fill=FG); y+=60
    for t,a,b in prs:
        d.text((G,y),t,font=F(34),fill=SUB); y+=50
        c.paste(a,(G+(HALF-a.width)//2,y)); c.paste(b,(2*G+HALF+(HALF-b.width)//2,y)); y+=max(a.height,b.height)+G+10
    c=c.crop((0,0,W,y)); c.save(out,quality=92); print(out,c.size)
# 1) owner's before/after: same rows as detail_before_after.jpg + hand
two_col(T5,E1,'Before: T5','After: T7_E1 (new skin/body detail + eyes E1)',[
    ('Full figure',(0,0,1936,2903),1700),
    ('Face',(820,170,1150,500),1100),
    ('Shoulder and arm (image left)',(500,590,880,1260),1250),
    ('Abdomen',(680,960,1260,1230),900),
    ('Hand (image left)',(130,1140,470,1470),1100)],V+'detail_before_after.jpg')
# 2) owner's eyes options: same layout as eyes_options.jpg
X0,Y0,X1,Y1=856,292,1072,376   # 1x head crop the old head4x sheet cut from
eb=(862,296,1068,372)
labels=['Now','E1 · more detail','E2 · more detail + his look']
parts=[]
for im,l in zip([A3,E1,E2],labels):
    h4=im.crop(eb).resize(((eb[2]-eb[0])*4,(eb[3]-eb[1])*4),Image.LANCZOS)
    parts.append((l,fit(h4,W-2*G)))
fw=(W-4*G)//3
faces=[fit(im.crop((810,150,1170,530)),fw) for im in [A3,E1,E2]]
flabels=['Now (eyes as T5)','E1 · more detail','E2 · more detail + his look']
H=G+sum(56+p.height+G for _,p in parts)+56+faces[0].height+80
c=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(c); y=G
for l,p in parts:
    d.text((G,y),l,font=F(40),fill=FG); y+=56; c.paste(p,(G,y)); y+=p.height+G
d.text((G,y),'Faces at portrait size (same skin pass under all three; only the eyes differ)',font=F(34),fill=SUB); y+=56
for i,(f,l) in enumerate(zip(faces,flabels)):
    x=G+i*(fw+G); c.paste(f,(x,y)); d.text((x,y+f.height+8),l,font=F(30),fill=FG)
y+=faces[0].height+56
c=c.crop((0,0,W,y)); c.save(V+'eyes_options.jpg',quality=92); print('eyes',c.size)
# 3) lead-only round compare: T6_E1 (round 2) vs T7_E1 (round 3)
two_col(T6,E1,'Round 2: T6_E1','Round 3: T7_E1',[
    ('Face',(820,170,1150,500),1100),
    ('Abdomen',(680,960,1260,1230),900),
    ('Eyes, close-up',(862,296,1068,372),900)],V+'round_compare.jpg')
