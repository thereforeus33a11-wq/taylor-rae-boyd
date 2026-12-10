import sys, json, numpy as np
from PIL import Image, ImageDraw
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=SCR+'/fix16/outline/herright'
OUT=R+'/review_r0_smooth/crops'
# usage: zoom.py name scale "kind:x0,y0,x1,y1;kind:..."
name=sys.argv[1]; S=int(sys.argv[2]); specs=sys.argv[3].split(';')
show_mask = len(sys.argv)>4
cells=[]
for sp in specs:
    k,b=sp.split(':'); x0,y0,x1,y1=map(int,b.split(','))
    imgs=[Image.open(f'{SCR}/fix14/herright/{k}_v14.png').convert('RGB'), Image.open(f'{R}/{k}_v16outline.png').convert('RGB')]
    cm=np.array(Image.open(f'{R}/{k}_outline_change_mask.png').convert('L'))>0
    row=[]
    for j,im in enumerate(imgs):
        c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST)
        d=ImageDraw.Draw(c)
        # ticks every 10px
        for x in range(x0 - x0%10 + 10, x1, 10):
            d.line([((x-x0)*S,0),((x-x0)*S,6)],fill=(255,0,255)); d.text(((x-x0)*S+1,6),str(x),fill=(255,0,255))
        for y in range(y0 - y0%10 + 10, y1, 10):
            d.line([(0,(y-y0)*S),(6,(y-y0)*S)],fill=(255,0,255)); d.text((7,(y-y0)*S-5),str(y),fill=(255,0,255))
        if j==1 and show_mask:
            # draw change-mask boundary as green dots
            sub=cm[y0:y1,x0:x1]
            from scipy import ndimage as ndi
            edge=sub ^ ndi.binary_erosion(sub)
            for (yy,xx) in np.argwhere(edge)[::2]:
                d.point(((xx+0.5)*S,(yy+0.5)*S),fill=(0,255,0))
        d.rectangle([0,c.height-12,140,c.height],fill=(255,255,255)); d.text((2,c.height-12),f'{k} {"v14" if j==0 else "v16"} {x0},{y0}',fill=(0,0,0))
        row.append(c)
    W=row[0].width*2+6; H=row[0].height
    cell=Image.new('RGB',(W,H),(255,0,255)); cell.paste(row[0],(0,0)); cell.paste(row[1],(row[0].width+6,0))
    cells.append(cell)
import os
COLS=int(os.environ.get('COLS','1'))
rows=[cells[i:i+COLS] for i in range(0,len(cells),COLS)]
W=max(sum(c.width+6 for c in r) for r in rows); H=sum(max(c.height for c in r)+6 for r in rows)
sh=Image.new('RGB',(W,H),(40,40,40)); y=0
for r in rows:
    x=0
    for c in r: sh.paste(c,(x,y)); x+=c.width+6
    y+=max(c.height for c in r)+6
sh.save(f'{OUT}/{name}.png'); print(sh.size)
