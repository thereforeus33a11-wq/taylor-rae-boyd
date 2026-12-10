import sys
from PIL import Image
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/detail_work/verify_clothing/'
name=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]) if len(sys.argv)>6 else 2
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS)
im.save(out+name+'.png'); print(out+name+'.png', im.size)
