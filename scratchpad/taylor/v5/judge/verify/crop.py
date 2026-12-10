import sys
from PIL import Image, ImageDraw, ImageFont
def crop(src, box, out, scale=2, grid=None):
    im = Image.open(src).convert('RGB')
    c = im.crop(box)
    c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS)
    if grid:
        d = ImageDraw.Draw(c)
        x0,y0,x1,y1 = box
        for x in range((x0//grid+1)*grid, x1, grid):
            X=(x-x0)*scale; d.line([(X,0),(X,c.height)], fill=(0,255,0), width=1); d.text((X+2,2), str(x), fill=(0,160,0))
        for y in range((y0//grid+1)*grid, y1, grid):
            Y=(y-y0)*scale; d.line([(0,Y),(c.width,Y)], fill=(255,0,255), width=1); d.text((2,Y+2), str(y), fill=(160,0,160))
    c.save(out)
if __name__=='__main__':
    src=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); out=sys.argv[3]; scale=float(sys.argv[4]); grid=int(sys.argv[5]) if len(sys.argv)>5 else None
    crop(src,box,out,scale,grid)
