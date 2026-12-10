import sys
from PIL import Image, ImageEnhance
SRC='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/detail_work/critic/'
im=Image.open(SRC).convert('RGB')
name=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); br=float(sys.argv[7]) if len(sys.argv)>7 else 1.0
c=im.crop((x0,y0,x1,y1))
c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS)
if br!=1.0: c=ImageEnhance.Brightness(c).enhance(br)
c.save(OUT+name+'.png'); print(OUT+name+'.png', c.size)
