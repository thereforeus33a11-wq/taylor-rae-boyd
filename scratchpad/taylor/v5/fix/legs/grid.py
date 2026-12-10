import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
def crop_grid(path, x0,y0,x1,y1, scale, out, step=10, label_step=50):
    im = Image.open(path).convert('RGB').crop((x0,y0,x1,y1))
    im = im.resize(((x1-x0)*scale,(y1-y0)*scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for x in range((x0//step+1)*step, x1, step):
        c = (255,0,0) if x%label_step==0 else (0,160,255)
        if x%label_step==0 or scale>=4:
            d.line([((x-x0)*scale,0),((x-x0)*scale,im.size[1])], fill=c, width=1)
        if x%label_step==0: d.text(((x-x0)*scale+2,2), str(x), fill=(255,0,0))
    for y in range((y0//step+1)*step, y1, step):
        c = (255,0,0) if y%label_step==0 else (0,160,255)
        if y%label_step==0 or scale>=4:
            d.line([(0,(y-y0)*scale),(im.size[0],(y-y0)*scale)], fill=c, width=1)
        if y%label_step==0: d.text((2,(y-y0)*scale+2), str(y), fill=(255,0,0))
    im.save(out)
if __name__=='__main__':
    a=sys.argv
    crop_grid(a[1], *map(int,a[2:6]), int(a[6]), a[7], *(map(int,a[8:10]) if len(a)>8 else ()))
