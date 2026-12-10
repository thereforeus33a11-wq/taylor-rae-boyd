import sys
from PIL import Image, ImageDraw
src, x0,y0,x1,y1 = sys.argv[1], *map(int, sys.argv[2:6]); scale=float(sys.argv[6]); out=sys.argv[7]
step=int(sys.argv[8]) if len(sys.argv)>8 else 50
im = Image.open(src).convert('RGB')
if 'flip' in out: pass
c = im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*scale), int((y1-y0)*scale)), Image.LANCZOS)
pad=40
canvas=Image.new('RGB',(c.width+pad,c.height+pad),(255,255,255)); canvas.paste(c,(pad,pad))
d=ImageDraw.Draw(canvas)
for x in range((x0//step+1)*step, x1, step):
    X=pad+int((x-x0)*scale); d.line([(X,pad-8),(X,pad)],fill=(0,0,255)); d.text((X-12,2),str(x),fill=(0,0,255))
    for Y in range(pad, canvas.height, 6): d.point((X,Y), fill=(0,200,255))
for y in range((y0//step+1)*step, y1, step):
    Y=pad+int((y-y0)*scale); d.line([(pad-8,Y),(pad,Y)],fill=(0,0,255)); d.text((0,Y-5),str(y),fill=(0,0,255))
    for X in range(pad, canvas.width, 6): d.point((X,Y), fill=(0,200,255))
canvas.save(out); print(out, canvas.size)
