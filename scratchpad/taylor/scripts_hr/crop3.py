import sys
from PIL import Image, ImageDraw
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review9/'
x0,y0,x1,y1=map(int,sys.argv[1:5]); s=float(sys.argv[5]); name=sys.argv[6]
vers=sys.argv[7].split(',') if len(sys.argv)>7 else ['src','v8','v9']
mode=Image.NEAREST if s>=3 else Image.LANCZOS
ims=[Image.open(d+f'herright_{v}.png') for v in vers]
cw,ch=int((x1-x0)*s),int((y1-y0)*s)
vertical = len(sys.argv)>8 and sys.argv[8]=='v'
if vertical:
    out=Image.new('RGB',(cw,ch*len(ims)+10*(len(ims)-1)),'white')
else:
    out=Image.new('RGB',(cw*len(ims)+10*(len(ims)-1),ch),'white')
for i,im in enumerate(ims):
    c=im.crop((x0,y0,x1,y1)).resize((cw,ch),mode)
    if vertical: out.paste(c,(0,i*(ch+10)))
    else: out.paste(c,(i*(cw+10),0))
out.save(d+f'tmp_hr_{name}.png')
print(out.size)
