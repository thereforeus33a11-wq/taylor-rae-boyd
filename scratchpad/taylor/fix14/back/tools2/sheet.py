# contact sheet: python3 sheet.py out.png scale img1 [img2 ...] -- x0,x1,y0,y1 ...
import sys
from PIL import Image, ImageDraw
args=sys.argv[1:]; out=args[0]; sc=int(args[1]); k=args.index('--')
imgs=[Image.open(p).convert('RGB') for p in args[2:k]]; boxes=[tuple(map(int,b.split(','))) for b in args[k+1:]]
rows=[]
for (x0,x1,y0,y1) in boxes:
    tiles=[im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST) for im in imgs]
    w=sum(t.width for t in tiles)+10*len(tiles); h=max(t.height for t in tiles)+16
    r=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(r); d.text((2,2),'%d-%d x %d-%d'%(x0,x1,y0,y1),fill='black')
    x=0
    for t in tiles: r.paste(t,(x,16)); x+=t.width+10
    rows.append(r)
W=max(r.width for r in rows); H=sum(r.height for r in rows)
S=Image.new('RGB',(W,H),'white'); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height
S.save(out)
