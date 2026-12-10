import sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review12/bare-front/'
name=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); z=float(sys.argv[6]) if len(sys.argv)>6 else 2
both = len(sys.argv)>7
a=Image.open('/home/user/kyoko-agent/taylor/bare_v12/front_bare.png').crop((x0,y0,x1,y1))
w,h=a.size
a=a.resize((int(w*z),int(h*z)),Image.LANCZOS)
if both:
    b=Image.open('/home/user/kyoko-agent/taylor/front_v12.png').crop((x0,y0,x1,y1)).resize((int(w*z),int(h*z)),Image.LANCZOS)
    c=Image.new('RGB',(a.width*2+10,a.height),(255,0,255)); c.paste(b,(0,0)); c.paste(a,(a.width+10,0)); a=c
a.save(S+name+'.png')
