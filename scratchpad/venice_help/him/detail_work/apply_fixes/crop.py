import sys
from PIL import Image, ImageEnhance
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
im=Image.open(src).convert('RGB')
# usage: name x0 y0 x1 y1 scale [bright]
name,x0,y0,x1,y1,s=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6])
b=float(sys.argv[7]) if len(sys.argv)>7 else 1.0
c=im.crop((x0,y0,x1,y1))
if b!=1.0: c=ImageEnhance.Brightness(c).enhance(b)
c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=6 else Image.LANCZOS)
c.save(name+'.png')
print(name,c.size)
