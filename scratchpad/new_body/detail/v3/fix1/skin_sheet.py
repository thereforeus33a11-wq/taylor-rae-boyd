"""cand_A3_sheet.jpg: T5 | cand_A | cand_A3, rows = full, torso, abdomen, face, upper arm/elbow, hand, neck"""
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
ims=[Image.open(D+p).convert('RGB') for p in ('tall5/T5.png','detail/cand_A.png','detail/v3/cand_A3.png')]
rows=[(0,0,1936,2903),(560,700,1360,1250),(760,1040,1140,1190),(860,330,1070,420),(500,800,700,1000),(140,1200,380,1440),(880,515,1020,600)]
CW=790; out=[]
for b in rows:
    w=b[2]-b[0]; h=b[3]-b[1]; s=CW/w; hh=int(h*s)
    r=Image.new('RGB',(CW*3+20,hh),(30,30,30))
    for i,im in enumerate(ims): r.paste(im.crop(b).resize((CW,hh),Image.LANCZOS),(i*(CW+10),0))
    out.append(r)
H=sum(r.height for r in out)+10*len(out)+30; S=Image.new('RGB',(CW*3+20,H),(30,30,30)); d=ImageDraw.Draw(S)
for i,t in enumerate(('T5','cand_A','cand_A3 (fix 1)')): d.text((i*(CW+10)+8,8),t,fill=(255,255,255))
y=30
for r in out: S.paste(r,(0,y)); y+=r.height+10
S.save(D+'detail/v3/cand_A3_sheet.jpg',quality=90); print(S.size)
