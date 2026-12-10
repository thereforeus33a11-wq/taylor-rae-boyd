import sys
from PIL import Image, ImageDraw
# usage: crop.py out x0 y0 x1 y1 scale [step]
out,x0,y0,x1,y1,sc=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6])
step=int(sys.argv[7]) if len(sys.argv)>7 else 50
ims=[Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/FRONT_v5.png').convert('RGB'),Image.open('U_reg.png')]
tiles=[]
for im in ims:
  c=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS)
  d=ImageDraw.Draw(c)
  for y in range((y0//step+1)*step,y1,step):
    yy=(y-y0)*sc; d.line([(0,yy),(c.size[0],yy)],fill=(255,0,0) if y%(step*2)==0 else (0,170,0)); d.text((2,yy+1),str(y),fill=(255,0,0))
  for x in range((x0//step+1)*step,x1,step):
    xx=(x-x0)*sc; d.line([(xx,0),(xx,c.size[1])],fill=(0,0,255) if x%(step*2)==0 else (120,120,255)); d.text((xx+2,2),str(x),fill=(0,0,255))
  tiles.append(c)
W=sum(t.size[0] for t in tiles)+10
o=Image.new('RGB',(W,tiles[0].size[1]),(255,255,255))
o.paste(tiles[0],(0,0)); o.paste(tiles[1],(tiles[0].size[0]+10,0))
o.save(out)
