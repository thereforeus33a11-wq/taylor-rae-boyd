import sys, colorsys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
pts = sys.argv[2:]
for p in pts:
    x,y,r = map(int,p.split(','))
    px=[im.getpixel((xx,yy)) for xx in range(x-r,x+r+1) for yy in range(y-r,y+r+1)]
    avg=tuple(sum(c[i] for c in px)//len(px) for i in range(3))
    h,s,v=colorsys.rgb_to_hsv(*[c/255 for c in avg])
    print(p, avg, 'hex #%02x%02x%02x'%avg, 'H=%.0f S=%.2f V=%.2f'%(h*360,s,v))
