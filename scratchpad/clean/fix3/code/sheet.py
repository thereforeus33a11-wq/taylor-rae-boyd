import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix3/code')
from z import *
from PIL import ImageDraw, ImageFont
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/'
fin1=Image.open(f'{S}/new_body/detail/mouth/final_E2_MB.png').convert('RGB')
m2i=Image.open(C+'master_2x/final_E2_MB_2x.png').convert('RGB')
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
FN=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
W=2400; GAP=24; BG=(28,28,30); TX=(235,235,235)
rows=[ ('Face (2x)',(840,220,1120,500),2),
       ('Brow and nose piercings (4x)',(915,265,1055,405),4),
       ('Ear hoop and choker (4x)',(960,395,1090,530),4),
       ('Hand, wrist cuff and nails (3x)',(150,1130,470,1450),3),
       ('Belt, buckle and navel ring (3x)',(860,1060,1040,1290),3),
       ('Boot and jeans hem (2x)',(740,2440,960,2860),2),
       ('Full figure',(0,0,1936,2903),None)]
blocks=[]
for title,box,z in rows:
    x0,y0,x1,y1=box
    if z is None:
        pw=(W-3*GAP)//2; z=pw/(x1-x0)
    pw=int(round((x1-x0)*z)); ph=int(round((y1-y0)*z))
    # cap panel width so a pair fits
    maxw=(W-3*GAP)//2
    if pw>maxw: s=maxw/pw; pw=maxw; ph=int(ph*s)
    before=fin1.crop(box).resize((pw,ph),Image.BICUBIC if z>=1 else Image.LANCZOS)
    after=m2i.crop((2*x0,2*y0,2*x1,2*y1)).resize((pw,ph),Image.BICUBIC if z>=2 else Image.LANCZOS)
    hh=50+40; blk=Image.new('RGB',(W,hh+ph+GAP),BG); d=ImageDraw.Draw(blk)
    d.text((GAP,10),title,font=FB,fill=TX)
    xl=(W-2*pw-GAP)//2
    d.text((xl,56),'Before',font=FN,fill=TX); d.text((xl+pw+GAP,56),'After',font=FN,fill=TX)
    blk.paste(before,(xl,hh)); blk.paste(after,(xl+pw+GAP,hh))
    blocks.append(blk)
head=Image.new('RGB',(W,120),BG); d=ImageDraw.Draw(head)
d.text((GAP,18),'Taylor, front art: before and after the clean-up',font=FB,fill=TX)
d.text((GAP,66),'Before = the current final (E2 eyes, MB mouth) enlarged.  After = the clean master, same size.  Design unchanged.',font=FN,fill=TX)
H=sum(b.height for b in blocks)+head.height
sheet=Image.new('RGB',(W,H),BG); y=0
for b in [head]+blocks: sheet.paste(b,(0,y)); y+=b.height
sheet.save(C+'clean_before_after.jpg',quality=92,subsampling=0)
print(sheet.size)
