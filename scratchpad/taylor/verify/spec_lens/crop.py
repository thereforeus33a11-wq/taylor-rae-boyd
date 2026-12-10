import sys
from PIL import Image
# usage: crop.py view x0 y0 x1 y1 scale outname
V={'f':'front','l':'her_left_side','b':'back','r':'her_right_side','t':'taylor_turnaround'}
v,x0,y0,x1,y1,s,out=sys.argv[1:8]
im=Image.open(f'/home/user/kyoko-agent/taylor/v3/{V.get(v,v)}.png')
c=im.crop((int(x0),int(y0),int(x1),int(y1)))
s=float(s)
c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
c.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/verify/spec_lens/'+out+'.png')
print(c.size)
