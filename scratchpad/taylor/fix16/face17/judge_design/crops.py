import sys
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
def gridcrop(path, box, s, out, step=20):
    im=Image.open(path).convert('RGB').crop(box)
    im=im.resize((im.width*s, im.height*s), Image.NEAREST)
    d=ImageDraw.Draw(im)
    x0,y0,x1,y1=box
    for x in range((x0//step+1)*step, x1, step):
        d.line(((x-x0)*s,0,(x-x0)*s,im.height), fill=(0,160,255), width=1)
        d.text(((x-x0)*s+2,2), str(x), fill=(0,0,255), font=F)
    for y in range((y0//step+1)*step, y1, step):
        d.line((0,(y-y0)*s,im.width,(y-y0)*s), fill=(0,160,255), width=1)
        d.text((2,(y-y0)*s+2), str(y), fill=(0,0,255), font=F)
    im.save(out)
if __name__=='__main__':
    p=sys.argv[1]; box=tuple(int(v) for v in sys.argv[2].split(',')); s=int(sys.argv[3]); out=sys.argv[4]
    st=int(sys.argv[5]) if len(sys.argv)>5 else 20
    gridcrop(T+p, box, s, out, st)
