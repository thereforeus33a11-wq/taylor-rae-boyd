import sys
from PIL import Image, ImageDraw
SRC='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
im=Image.open(SRC).convert('RGB')
def crop(name,x0,y0,x1,y1,scale=2,grid=0):
    c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*scale,(y1-y0)*scale),Image.LANCZOS)
    if grid:
        d=ImageDraw.Draw(c)
        for gx in range((x0//grid+1)*grid,x1,grid):
            X=(gx-x0)*scale; d.line([(X,0),(X,c.height)],fill=(0,255,255),width=1); d.text((X+2,2),str(gx),fill=(0,255,255))
        for gy in range((y0//grid+1)*grid,y1,grid):
            Y=(gy-y0)*scale; d.line([(0,Y),(c.width,Y)],fill=(0,255,255),width=1); d.text((2,Y+2),str(gy),fill=(0,255,255))
    c.save(name+'.png')
if __name__=='__main__':
    a=sys.argv
    crop(a[1],*map(int,a[2:6]),scale=int(a[6]) if len(a)>6 else 2,grid=int(a[7]) if len(a)>7 else 0)
