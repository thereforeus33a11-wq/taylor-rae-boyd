import sys, glob
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
out=sys.argv[1]; fs=sys.argv[2:]; H=1300
ims=[Image.open(p).convert('RGB') for p in fs]; ims=[i.resize((int(i.width*H/i.height),H),Image.LANCZOS) for i in ims]
ims=[i.crop((int(i.width*0.2),0,int(i.width*0.8),H)) for i in ims]
c=Image.new('RGB',(sum(i.width for i in ims)+10*len(ims),H+36),'white'); x=0; d=ImageDraw.Draw(c)
for p,i in zip(fs,ims):
    c.paste(i,(x,36)); d.text((x+4,6),p.split('/')[-1].replace('-edit','').replace('.png','')[:30],fill=(0,0,0),font=f); x+=i.width+10
c.save(out)
