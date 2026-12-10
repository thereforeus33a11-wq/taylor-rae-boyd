import sys
from PIL import Image, ImageDraw
src,x0,y0,x1,y1,step,s,out=sys.argv[1:9]
x0,y0,x1,y1,step=map(int,(x0,y0,x1,y1,step)); s=float(s)
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
d=ImageDraw.Draw(im)
for x in range((x0//step+1)*step,x1,step):
    X=(x-x0)*s; d.line([(X,0),(X,im.height)],fill=(0,255,0),width=1); d.text((X+2,2),str(x),fill=(0,120,0))
for y in range((y0//step+1)*step,y1,step):
    Y=(y-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(0,255,0),width=1); d.text((2,Y+2),str(y),fill=(0,120,0))
im.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/spec/outfit/'+out); print(im.size)
