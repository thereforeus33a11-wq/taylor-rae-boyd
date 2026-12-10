import sys, numpy as np
from PIL import Image, ImageDraw
def crop(path, x0,y0,x1,y1, scale, out, grid=10, label=True):
    im = Image.open(path).convert('RGB').crop((x0,y0,x1,y1))
    im = im.resize(((x1-x0)*scale,(y1-y0)*scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    if grid:
        for x in range((x0//grid+1)*grid, x1, grid):
            X=(x-x0)*scale
            col=(255,0,255) if x%50==0 else (60,140,220)
            d.line([(X,0),(X,im.height)], fill=col, width=1)
            if label and x%10==0: d.text((X+2,2), str(x), fill=(255,0,255) if x%50==0 else (0,60,160))
        for y in range((y0//grid+1)*grid, y1, grid):
            Y=(y-y0)*scale
            col=(255,0,255) if y%50==0 else (60,140,220)
            d.line([(0,Y),(im.width,Y)], fill=col, width=1)
            if label and y%10==0: d.text((2,Y+2), str(y), fill=(255,0,255) if y%50==0 else (0,60,160))
    im.save(out)
if __name__=='__main__':
    a=sys.argv
    crop(a[1], int(a[2]),int(a[3]),int(a[4]),int(a[5]), int(a[6]), a[7], int(a[8]) if len(a)>8 else 10)
