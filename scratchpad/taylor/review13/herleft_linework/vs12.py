import sys
from PIL import Image, ImageDraw
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herleft/'
out=sys.argv[1]; boxes=[tuple(map(int,b.split(','))) for b in sys.argv[3:]]; sc=int(sys.argv[2])
A=Image.open('/home/user/kyoko-agent/taylor/herleft_v12.png').convert('RGB'); B=Image.open(F+'clothed_v13.png').convert('RGB')
tiles=[]
for (x0,y0,x1,y1) in boxes:
    a=A.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST); b=B.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    t=Image.new('RGB',(a.width*2+6,a.height+14),'white'); t.paste(a,(0,14)); t.paste(b,(a.width+6,14)); ImageDraw.Draw(t).text((2,1),'%d,%d-%d,%d  v12 | v13'%(x0,y0,x1,y1),fill='black'); tiles.append(t)
W=max(t.width for t in tiles); H=sum(t.height+6 for t in tiles)
P=Image.new('RGB',(W,H),'red'); y=0
for t in tiles: P.paste(t,(0,y)); y+=t.height+6
P.save(out)
