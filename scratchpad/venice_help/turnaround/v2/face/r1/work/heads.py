import sys
from PIL import Image
CANON='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
box=tuple(int(v) for v in sys.argv[2].split(','))  # orig coords
files=sys.argv[3:]; ims=[]
for f in files:
    im=(Image.open(CANON) if f=='canon' else Image.open(f)).convert('RGB').crop(box); ims.append(im)
w,h=ims[0].size; sc=min(1.0, 1900/(w*len(ims)))*float(sys.argv[4] if False else 1)
W=Image.new('RGB',(w*len(ims),h)); [W.paste(im,(k*w,0)) for k,im in enumerate(ims)]
tw=min(1900,w*len(ims)*3); W=W.resize((tw,int(h*tw/(w*len(ims)))),Image.LANCZOS); W.save(sys.argv[1])
