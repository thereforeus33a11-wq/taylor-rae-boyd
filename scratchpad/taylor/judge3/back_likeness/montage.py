import sys
from PIL import Image, ImageDraw
# usage: out x0 y0 x1 y1 scale file1 file2 ...
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); files=sys.argv[7:]
tiles=[]
for f in files:
    im=Image.open(f).convert('RGB')
    # normalize to 1696 width-based coords if size differs: scale by height to 2528
    if im.size!=(1696,2528):
        r=2528/im.height
        im=im.resize((int(im.width*r),2528), Image.LANCZOS)
        # center horizontally
        c=Image.new('RGB',(1696,2528),(200,200,200)); c.paste(im,((1696-im.width)//2,0)); im=c
    t=im.crop((x0,y0,x1,y1)); t=t.resize((int(t.width*s),int(t.height*s)),Image.LANCZOS)
    d=ImageDraw.Draw(t); d.rectangle((0,0,len(f.split('/')[-1])*7+10,16),fill=(255,255,255)); d.text((3,2),f.split('/')[-1].replace('n21back__',''),fill=(0,0,0))
    tiles.append(t)
W=sum(t.width for t in tiles)+5*(len(tiles)-1); H=max(t.height for t in tiles)
m=Image.new('RGB',(W,H),(255,255,255)); x=0
for t in tiles: m.paste(t,(x,0)); x+=t.width+5
m.save(out); print(m.size)
