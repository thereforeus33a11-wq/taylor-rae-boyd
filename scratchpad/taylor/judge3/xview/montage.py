from PIL import Image, ImageDraw
import sys
out=sys.argv[1]; box=eval(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2]!='full' else None; scale=float(sys.argv[3]); fs=sys.argv[4:]
ims=[]
for f in fs:
  im=Image.open(f).convert('RGB')
  if box: im=im.crop(box)
  im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS)
  ims.append(im)
W=sum(i.width for i in ims)+10*(len(ims)-1); H=max(i.height for i in ims)
c=Image.new('RGB',(W,H),(255,255,255)); x=0
for i in ims:
  c.paste(i,(x,0)); 
  d=ImageDraw.Draw(c)
  # gridlines every 100px original
  x+=i.width+10
c.save(out)
