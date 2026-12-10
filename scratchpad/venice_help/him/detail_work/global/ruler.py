import sys
from PIL import Image, ImageDraw
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/'
x0,y0,x1,y1,scale,name=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
step=int(sys.argv[7]) if len(sys.argv)>7 else 20
im=Image.open(P+'him_front_Apose.png').convert('RGB')
c=im.crop((x0,y0,x1,y1))
c=c.resize((int((x1-x0)*scale),int((y1-y0)*scale)),Image.LANCZOS)
d=ImageDraw.Draw(c)
for y in range((y0//step+1)*step,y1,step):
    sy=(y-y0)*scale
    big = y%(step*5)==0
    d.line([(0,sy),(30 if big else 12,sy)],fill=(255,0,0),width=2)
    if big: d.text((34,sy-6),str(y),fill=(255,0,0))
for x in range((x0//step+1)*step,x1,step):
    sx=(x-x0)*scale
    big = x%(step*5)==0
    d.line([(sx,0),(sx,30 if big else 12)],fill=(0,0,255),width=2)
    if big: d.text((sx+3,34),str(x),fill=(0,0,255))
c.save(P+'detail_work/global/'+name+'.png')
