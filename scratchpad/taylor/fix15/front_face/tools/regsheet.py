import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; files=sys.argv[2:]; tile=400; cols=4
rows=(len(files)+cols-1)//cols
P=Image.new('RGB',(cols*tile,rows*(tile+16)),'white'); d=ImageDraw.Draw(P)
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB').resize((800,800))
    dd=ImageDraw.Draw(im)
    dd.line([(400,0),(400,800)],fill=(255,0,255)); 
    for y in (95,270,415,470): dd.line([(0,y),(800,y)],fill=(0,160,255))
    im=im.resize((tile,tile),Image.LANCZOS); x,y=(i%cols)*tile,(i//cols)*(tile+16)
    P.paste(im,(x,y+16)); d.text((x+2,y+2),f"{i}:{f.split('/')[-1][:50]}",fill='black')
P.save(out)
