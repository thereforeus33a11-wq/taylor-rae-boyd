import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C
from PIL import Image, ImageDraw
# usage: cmpn.py view box z out label=path ...
v=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); z=float(sys.argv[3]); out=sys.argv[4]
ims=[]
for spec in sys.argv[5:]:
    lb,p=spec.split('=',1)
    im=Image.fromarray(C.load_canon(v)) if p=='canon' else Image.open(p).convert('RGB')
    c=im.crop(box); c=c.resize((int(c.width*z),int(c.height*z)),Image.LANCZOS); ims.append((lb,c))
W=sum(c.width for _,c in ims)+8*(len(ims)-1); H=ims[0][1].height+20
s=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(s); x=0
for lb,c in ims: s.paste(c,(x,20)); d.text((x+4,4),lb,fill=(0,0,0)); x+=c.width+8
C.save_any(s,out)
