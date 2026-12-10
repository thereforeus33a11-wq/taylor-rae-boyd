import sys
from PIL import Image, ImageDraw
def grid(src,out,box,sc,step,mirror=False):
    im=Image.open(src).convert('RGB')
    if mirror:
        from PIL import ImageOps; im=ImageOps.mirror(im)
    c=im.crop(box); c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS if sc<1 else Image.NEAREST); d=ImageDraw.Draw(c)
    x0,y0=box[0],box[1]
    for x in range((x0//step+1)*step,box[2],step): d.line([((x-x0)*sc,0),((x-x0)*sc,c.height)],fill=(0,160,255)); d.text(((x-x0)*sc+2,2),str(x),fill=(0,0,200))
    for y in range((y0//step+1)*step,box[3],step): d.line([(0,(y-y0)*sc),(c.width,(y-y0)*sc)],fill=(0,160,255)); d.text((2,(y-y0)*sc+2),str(y),fill=(0,0,200))
    c.save(out)
if __name__=='__main__':
    a=sys.argv
    grid(a[1],a[2],tuple(map(int,a[3:7])),float(a[7]),int(a[8]),len(a)>9 and a[9]=='m')
