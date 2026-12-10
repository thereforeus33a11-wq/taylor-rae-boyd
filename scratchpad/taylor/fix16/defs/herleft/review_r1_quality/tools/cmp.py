import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'; R=H+'/review_r1_quality'
c=Image.open(f'{H}/bare_v16defs.png').convert('RGB')
items=[('v14 serratus',(762,682,804,728)),('v14 ab/hip line',(700,930,742,976)),('v14 elbow V',(870,764,912,810)),('v14 malleolus',(896,2240,938,2286)),
       ('NEW rib_margin',(722,790,764,836)),('NEW thigh_IT mid',(836,1440,878,1486)),('NEW gastroc',(922,1955,964,2001)),('NEW calf groove',(870,1860,912,1906)),('NEW vastus',(822,1574,864,1620)),('NEW collarbone',(764,492,806,538))]
z=6; W=42*z
out=Image.new('RGB',(5*(W+6),2*(W+20)),'white'); d=ImageDraw.Draw(out)
for i,(n,b) in enumerate(items):
    im=c.crop(b).resize((W,W),Image.NEAREST)
    x=(i%5)*(W+6); y=(i//5)*(W+20)
    out.paste(im,(x,y+16)); d.text((x+2,y+2),f'{n} {b[:2]}',fill='black')
out.save(R+'/q07_linecompare_6x.png'); print(out.size)
