import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
fin=Image.open(sys.argv[1]) if len(sys.argv)>4 and sys.argv[4]!='-' else Image.open(S+'/new_body/detail/mouth/final_E2_MB.png')
x0,y0,x1,y1=map(int,sys.argv[2].split(','))
z=int(sys.argv[3])
c=fin.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST)
d=ImageDraw.Draw(c)
step=10 if z>=4 else 50
for x in range((x0//step+1)*step,x1,step):
    d.line([((x-x0)*z,0),((x-x0)*z,6)],fill=(0,255,0)); 
    if x%50==0: d.text(((x-x0)*z+2,8),str(x),fill=(0,255,0))
for y in range((y0//step+1)*step,y1,step):
    d.line([(0,(y-y0)*z),(6,(y-y0)*z)],fill=(0,255,0))
    if y%50==0: d.text((8,(y-y0)*z+2),str(y),fill=(0,255,0))
c.save(sys.argv[1] if len(sys.argv)<=4 else sys.argv[5])
