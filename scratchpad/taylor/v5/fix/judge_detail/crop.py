import sys
from PIL import Image, ImageDraw
A=Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/Q13.png').convert('RGB')
B=Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/FRONT_v6.png').convert('RGB')
def crop(x0,y0,x1,y1,s,out,grid=0,only=False):
    ims=[B] if only else [A,B]
    tiles=[]
    for im in ims:
        c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=4 else Image.LANCZOS)
        if grid:
            d=ImageDraw.Draw(c)
            for gx in range((x0//grid+1)*grid,x1,grid):
                d.line([((gx-x0)*s,0),((gx-x0)*s,c.height)],fill=(0,200,255),width=1)
                d.text(((gx-x0)*s+2,2),str(gx),fill=(0,0,255))
            for gy in range((y0//grid+1)*grid,y1,grid):
                d.line([(0,(gy-y0)*s),(c.width,(gy-y0)*s)],fill=(0,200,255),width=1)
                d.text((2,(gy-y0)*s+2),str(gy),fill=(0,0,255))
        tiles.append(c)
    W=sum(t.width for t in tiles)+10*(len(tiles)-1)
    s_=Image.new('RGB',(W,tiles[0].height),'white'); x=0
    for t in tiles: s_.paste(t,(x,0)); x+=t.width+10
    s_.save(out)
if __name__=='__main__':
    a=sys.argv
    crop(int(a[1]),int(a[2]),int(a[3]),int(a[4]),int(a[5]),a[6],int(a[7]) if len(a)>7 else 0, len(a)>8)
