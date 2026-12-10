import sys
from PIL import Image, ImageDraw
def sheet(img, boxes, out, s=3, maxw=1400):
    im=Image.open(img).convert('RGB')
    tiles=[]
    for b in boxes:
        x0,y0,x1,y1=b; t=im.crop(b).resize(((x1-x0)*s,(y1-y0)*s),Image.LANCZOS)
        d=ImageDraw.Draw(t); d.text((3,3),'%d,%d'%(x0,y0),fill=(255,0,0)); tiles.append(t)
    rows=[];row=[];w=0
    for t in tiles:
        if w+t.width>maxw and row: rows.append(row); row=[]; w=0
        row.append(t); w+=t.width+6
    rows.append(row)
    H=sum(max(t.height for t in r)+6 for r in rows); W=max(sum(t.width+6 for t in r) for r in rows)
    o=Image.new('RGB',(W,H),'white'); y=0
    for r in rows:
        x=0
        for t in r: o.paste(t,(x,y)); x+=t.width+6
        y+=max(t.height for t in r)+6
    o.save(out)
if __name__=='__main__':
    img=sys.argv[1]; out=sys.argv[2]; s=int(sys.argv[3])
    boxes=[tuple(map(int,b.split(','))) for b in sys.argv[4:]]
    sheet(img,boxes,out,s)
