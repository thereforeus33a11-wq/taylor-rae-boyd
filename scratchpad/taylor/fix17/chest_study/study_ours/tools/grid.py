import sys
from PIL import Image, ImageDraw, ImageFont
def grid(src, box, scale, out, step=10, label=True):
    im = Image.open(src).convert('RGB').crop(box)
    w,h = im.size
    im = im.resize((w*scale, h*scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    x0,y0 = box[0], box[1]
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
    except Exception:
        f = ImageFont.load_default()
    for x in range((x0//step+1)*step, box[2], step):
        X=(x-x0)*scale
        c=(0,160,255) if x%50 else (255,0,255)
        d.line([(X,0),(X,h*scale)], fill=c, width=1)
        if label and x%50==0: d.text((X+2,2), str(x), fill=(255,0,255), font=f)
    for y in range((y0//step+1)*step, box[3], step):
        Y=(y-y0)*scale
        c=(0,160,255) if y%50 else (255,0,255)
        d.line([(0,Y),(w*scale,Y)], fill=c, width=1)
        if label and y%50==0: d.text((2,Y+2), str(y), fill=(255,0,255), font=f)
    im.save(out)
if __name__=='__main__':
    src,out=sys.argv[1],sys.argv[2]
    box=tuple(int(v) for v in sys.argv[3].split(','))
    scale=int(sys.argv[4]); step=int(sys.argv[5]) if len(sys.argv)>5 else 10
    grid(src,box,scale,out,step)
