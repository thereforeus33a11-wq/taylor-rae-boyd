from PIL import Image, ImageDraw
import sys
f,box,out,sc=sys.argv[1],eval(sys.argv[2]),sys.argv[3],float(sys.argv[4])
step=int(sys.argv[5]) if len(sys.argv)>5 else 25
im=Image.open(f).convert('RGB').crop(box)
im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
d=ImageDraw.Draw(im)
for y in range((box[1]//step+1)*step,box[3],step):
  yy=(y-box[1])*sc; d.line([(0,yy),(8,yy)],fill=(255,0,0),width=2); d.text((10,yy-6),str(y),fill=(255,0,0))
for x in range((box[0]//step+1)*step,box[2],step):
  xx=(x-box[0])*sc; d.line([(xx,0),(xx,8)],fill=(0,0,255),width=2); d.text((xx-8,10),str(x),fill=(0,0,255))
im.save(out)
