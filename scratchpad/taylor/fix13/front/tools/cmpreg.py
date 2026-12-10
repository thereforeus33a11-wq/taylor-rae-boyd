import sys
from PIL import Image, ImageDraw
# cmpreg.py out x0 y0 x1 y1 scale img...
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); fs=sys.argv[7:]
ims=[Image.open(f).convert('RGB').crop((x0,y0,x1,y1)) for f in fs]
w=int((x1-x0)*sc); h=int((y1-y0)*sc)
P=Image.new('RGB',((w+6)*len(ims),h+14),'white'); d=ImageDraw.Draw(P)
for i,(f,im) in enumerate(zip(fs,ims)):
    P.paste(im.resize((w,h),Image.LANCZOS),(i*(w+6),14)); d.text((i*(w+6)+2,1),f.split('/')[-1][:40],fill='black')
P.save(out)
