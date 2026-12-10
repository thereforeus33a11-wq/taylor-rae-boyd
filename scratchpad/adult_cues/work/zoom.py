import sys
from PIL import Image, ImageDraw
def zoom(src, box, z, step, out):
    img=Image.open(src).convert('RGB')
    c=img.crop(box).resize(((box[2]-box[0])*z,(box[3]-box[1])*z),Image.LANCZOS)
    m=24
    C=Image.new('RGB',(c.size[0]+m,c.size[1]+m),'white'); C.paste(c,(m,m)); d=ImageDraw.Draw(C)
    for x in range((box[0]//step+1)*step, box[2], step):
        X=m+(x-box[0])*z; d.line([(X,m-6),(X,m)],fill=(255,0,0)); d.text((X-8,0),str(x),fill=(0,0,0))
    for y in range((box[1]//step+1)*step, box[3], step):
        Y=m+(y-box[1])*z; d.line([(m-6,Y),(m,Y)],fill=(255,0,0)); d.text((0,Y-5),str(y)[-3:],fill=(0,0,0))
    C.save(out)
if __name__=='__main__':
    src,out=sys.argv[1],sys.argv[2]; box=tuple(map(int,sys.argv[3].split(','))); z=int(sys.argv[4]); step=int(sys.argv[5])
    zoom(src,box,z,step,out)
