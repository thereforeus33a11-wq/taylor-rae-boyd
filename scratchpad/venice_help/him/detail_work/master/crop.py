import sys
from PIL import Image
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
im=Image.open(src).convert('RGB')
# usage: crop.py name x0 y0 x1 y1 scale
name,x0,y0,x1,y1,s=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6])
c=im.crop((x0,y0,x1,y1))
c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
c.save(name+'.png')
print(name,c.size)
