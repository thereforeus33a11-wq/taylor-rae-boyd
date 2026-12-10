import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/tools')
from boxes import BOX
from PIL import Image, ImageDraw, ImageFont
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/census/verify/'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
ims={'C':Image.open(B+'clothed_v14.png').convert('RGB'),'B':Image.open(B+'bare_v14.png').convert('RGB')}
# each box: crop with 25px margin, scale 3x, draw box; tile 4 per sheet
items=[(k,v[0],im) for k,v in BOX.items() for im in v[1]]
cells=[]
for k,(x0,y0,x1,y1),im in items:
    m=22
    cx0,cy0,cx1,cy1=x0-m,y0-m,x1+m,y1+m
    s=3 if max(cx1-cx0,cy1-cy0)<=150 else 2
    c=ims[im].crop((cx0,cy0,cx1,cy1)).resize(((cx1-cx0)*s,(cy1-cy0)*s),Image.LANCZOS)
    d=ImageDraw.Draw(c)
    d.rectangle([m*s,m*s,(x1-cx0)*s,(y1-cy0)*s],outline=(255,0,255),width=1)
    lab=Image.new('RGB',(c.width,14),'white'); ImageDraw.Draw(lab).text((1,0),f'{im} {k} {x0},{y0},{x1},{y1}',fill=(0,0,0),font=font)
    cell=Image.new('RGB',(c.width,c.height+14),'white'); cell.paste(lab,(0,0)); cell.paste(c,(0,14))
    cells.append(cell)
# pack into sheets max 1500x1000
sheets=[];cur=[];
x=y=rowh=0; W=1500;H=1000
sheet=Image.new('RGB',(W,H),'white'); n=0
for cell in cells:
    if cell.width>W: cell=cell.resize((W,int(cell.height*W/cell.width)))
    if x+cell.width>W: x=0;y+=rowh+4;rowh=0
    if y+cell.height>H:
        sheet.save(O+f'v_{n:02d}.png'); n+=1; sheet=Image.new('RGB',(W,H),'white'); x=y=rowh=0
    sheet.paste(cell,(x,y)); x+=cell.width+4; rowh=max(rowh,cell.height)
sheet.save(O+f'v_{n:02d}.png'); print('sheets',n+1,'cells',len(cells))
