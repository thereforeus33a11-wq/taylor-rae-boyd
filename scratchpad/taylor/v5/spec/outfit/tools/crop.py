import sys
from PIL import Image
# usage: crop.py src x0 y0 x1 y1 scale outname
src,x0,y0,x1,y1,s,out=sys.argv[1:8]
im=Image.open(src).convert('RGB')
c=im.crop((int(x0),int(y0),int(x1),int(y1)))
s=float(s)
c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
c.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/spec/outfit/'+out)
print(c.size)
