import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; fs=sys.argv[2:]
ims=[Image.open(f) for f in fs]
h=max(i.height for i in ims); w=sum(i.width for i in ims)+10*(len(ims)-1)
m=Image.new('RGB',(w,h+30),'white'); x=0; d=ImageDraw.Draw(m)
for f,i in zip(fs,ims):
    m.paste(i,(x,30)); d.text((x+5,5),f.split('/')[-1],fill='black'); x+=i.width+10
m.save(out)
