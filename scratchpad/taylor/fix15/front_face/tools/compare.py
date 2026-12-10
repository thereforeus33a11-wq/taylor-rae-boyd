"""Compare sheets: whole figure, head close-up (plain and with guides), new head vs OG. Run from fix15/front_face."""
from PIL import Image, ImageDraw, ImageFont
try:
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22); Fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except Exception:
    F=ImageFont.load_default(); Fs=F
c14=Image.open('../../fix14/front/clothed_v14.png').convert('RGB'); b14=Image.open('../../fix14/front/bare_v14.png').convert('RGB')
c15=Image.open('clothed_v15face.png').convert('RGB'); b15=Image.open('bare_v15face.png').convert('RGB')
labels=['Clothed v14','Clothed v15face (new head)','Bare v14','Bare v15face (new head)']
W,H=636,948
P=Image.new('RGB',(W*4+50,H+50),'white'); d=ImageDraw.Draw(P)
for i,(im,l) in enumerate(zip([c14,c15,b14,b15],labels)):
    x=10+i*(W+10); P.paste(im.resize((W,H),Image.LANCZOS),(x,45)); d.text((x+4,10),l,fill='black',font=F)
P.save('compare_whole_v14_vs_v15face.png')
box=(560,0,1040,560); s=1.25
w,h=int(480*s),int(560*s)
for guides in (False,True):
    P=Image.new('RGB',(w*4+50,h+50),'white'); d=ImageDraw.Draw(P)
    for i,(im,l) in enumerate(zip([c14,c15,b14,b15],labels)):
        cr=im.crop(box).resize((w,h),Image.LANCZOS)
        if guides:
            dd=ImageDraw.Draw(cr)
            X=(800-560)*s; dd.line([(X,0),(X,h)],fill=(255,0,255),width=1)
            for Y in (274*s,411*s): dd.line([(0,Y),(w,Y)],fill=(0,170,255),width=1)
        x=10+i*(w+10); P.paste(cr,(x,45)); d.text((x+4,10),l,fill='black',font=F)
    P.save('compare_head_guides_v14_vs_v15face.png' if guides else 'compare_head_v14_vs_v15face.png')
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
og1=Image.open(U+'682ff3a1-image.png').convert('RGB')
og2=Image.open(U+'33a7fbe2-image.jpg').convert('RGB').crop((290,330,600,760))
hh=700
ims=[og2.resize((int(og2.width*hh/og2.height),hh),Image.LANCZOS), og1.resize((int(og1.width*hh/og1.height),hh),Image.LANCZOS),
     c15.crop(box).resize((int(480*hh/560),hh),Image.LANCZOS), b15.crop(box).resize((int(480*hh/560),hh),Image.LANCZOS)]
ll=['OG comic p2 (front-facing panel)','OG face close-up 682ff3a1','New clothed head','New bare head']
P=Image.new('RGB',(sum(i.width for i in ims)+50,hh+50),'white'); d=ImageDraw.Draw(P); x=10
for im,l in zip(ims,ll):
    P.paste(im,(x,45)); d.text((x+4,10),l,fill='black',font=Fs); x+=im.width+10
P.save('compare_head_v15face_vs_OG.png')
print('compare sheets ok')
