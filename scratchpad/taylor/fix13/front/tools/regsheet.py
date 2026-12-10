import sys
from PIL import Image, ImageDraw
f=sys.argv[1]; out=sys.argv[2]
im=Image.open(f).convert('RGB')
regs=[(620,90,1100,700),(540,960,1070,1270),(340,1020,610,1290),(1070,1020,1340,1290),(560,2260,1040,2430)]
crops=[im.crop(r) for r in regs]
# layout: col1 chest+head (480x610), col2 pelvis (530x310) over feet (480x170), col3 hands stacked (270x270 each)
P=Image.new('RGB',(480+530+270+20,620),'white')
P.paste(crops[0],(0,0)); P.paste(crops[1],(490,0)); P.paste(crops[4],(490,320)); P.paste(crops[2],(1030,0)); P.paste(crops[3],(1030,280))
ImageDraw.Draw(P).text((5,5),f.split('/')[-1],fill='black')
P.save(out)
