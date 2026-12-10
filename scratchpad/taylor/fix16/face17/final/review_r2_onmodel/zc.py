import sys
from PIL import Image, ImageDraw
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/'
V14='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
def crop(kind,box,s,out,grid=0,src=None):
    p = src or (F+kind+'_v17face.png')
    im=Image.open(p).convert('RGB').crop(box)
    im=im.resize((im.width*s,im.height*s),Image.NEAREST)
    if grid:
        d=ImageDraw.Draw(im)
        x0,y0=box[0],box[1]
        for x in range((x0//grid+1)*grid, box[2], grid):
            d.line([( (x-x0)*s,0),((x-x0)*s,im.height)],fill=(0,160,255),width=1)
            d.text(((x-x0)*s+2,2),str(x),fill=(0,0,255))
        for y in range((y0//grid+1)*grid, box[3], grid):
            d.line([(0,(y-y0)*s),(im.width,(y-y0)*s)],fill=(0,160,255),width=1)
            d.text((2,(y-y0)*s+2),str(y),fill=(0,0,255))
    im.save(out)
if __name__=='__main__':
    kind=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); s=int(sys.argv[3]); out=sys.argv[4]; g=int(sys.argv[5]) if len(sys.argv)>5 else 0
    src=sys.argv[6] if len(sys.argv)>6 else None
    crop(kind,box,s,out,g,src)
