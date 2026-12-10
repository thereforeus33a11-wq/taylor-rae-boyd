from PIL import Image, ImageDraw; import numpy as np
C=Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/FRONT_v5.png').convert('RGB')
U=Image.open('/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/af7a4a11-image.png').convert('RGB')
s=1.013
Ur=U.resize((round(1664*s),round(2496*s)),Image.BICUBIC)
Ureg=Image.new('RGB',C.size,(255,255,255)); Ureg.paste(Ur,(6,0))
Ureg.save('U_reg.png')
# blend
b=Image.blend(C,Ureg,0.5); 
def grid(im):
  d=ImageDraw.Draw(im)
  for y in range(0,im.size[1],100):
    d.line([(0,y),(im.size[0],y)],fill=(255,0,0) if y%500==0 else (0,160,0),width=1)
    d.text((2,y+2),str(y),fill=(255,0,0))
  for x in range(0,im.size[0],100):
    d.line([(x,0),(x,im.size[1])],fill=(0,0,255) if x%500==0 else (150,150,255),width=1)
    d.text((x+2,2),str(x),fill=(0,0,255))
  return im
sb=Image.new('RGB',(C.size[0]*2,C.size[1]))
sb.paste(grid(C.copy()),(0,0)); sb.paste(grid(Ureg.copy()),(C.size[0],0))
sb.resize((sb.size[0]//2,sb.size[1]//2)).save('sbs_full.png')
grid(b).resize((848,1264)).save('blend_full.png')
