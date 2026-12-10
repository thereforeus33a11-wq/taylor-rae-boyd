import sys
from PIL import Image, ImageDraw
# usage: strip.py y0 y1 scale out [x ranges per view as x0:x1]
y0,y1=int(sys.argv[1]),int(sys.argv[2]); s=float(sys.argv[3]); out=sys.argv[4]
names=['front','her_left_side','back','her_right_side']
xr=sys.argv[5:] if len(sys.argv)>5 else ['300:1400']*4
ims=[]
for n,r in zip(names,xr):
    a,b=map(int,r.split(':'))
    im=Image.open('/home/user/kyoko-agent/taylor/v3/%s.png'%n).convert('RGB').crop((a,y0,b,y1))
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    # grid lines every 50px source
    for yy in range(((y0//50)+1)*50,y1,50):
        Y=int((yy-y0)*s); d.line([(0,Y),(8,Y)],fill=(255,0,0)); d.text((10,Y-5),str(yy),fill=(255,0,0))
    ims.append(im)
W=sum(i.width for i in ims)+10*3; H=max(i.height for i in ims)
c=Image.new('RGB',(W,H),(255,255,255)); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width+10
c.save(out)
