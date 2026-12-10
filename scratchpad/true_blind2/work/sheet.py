import sys
from PIL import Image
suf=sys.argv[1]; out=sys.argv[2]
fs=['/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/final/clothed_front.png']+[f'D{i}{suf}.png' for i in range(1,8)]
tw,th=240,360; c=Image.new('RGB',(tw*8,th))
for i,f in enumerate(fs): c.paste(Image.open(f).convert('RGB').resize((tw,th),Image.LANCZOS),(i*tw,0))
c.save(out)
