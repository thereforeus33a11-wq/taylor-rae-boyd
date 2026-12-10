import sys
from PIL import Image, ImageDraw
# grid.py dst img1 img2 ... : 640 crops, box 120-520 x, 200-600 y, gridlines every 20 px (labels every 40)
box=(120,200,520,600); tiles=[]
for f in sys.argv[2:]:
    im=Image.open(f).convert('RGB').resize((640,640),Image.LANCZOS).crop(box).resize((800,800),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for v in range(0,401,20):
        col=(0,200,255) if v%40==0 else (0,120,160)
        d.line([(v*2,0),(v*2,800)],fill=col,width=1); d.line([(0,v*2),(800,v*2)],fill=col,width=1)
        if v%40==0: d.text((v*2+2,2),str(box[0]+v),fill=(255,255,0)); d.text((2,v*2+2),str(box[1]+v),fill=(255,255,0))
    tiles.append(im)
W=Image.new('RGB',(800*len(tiles),800)); [W.paste(t,(800*k,0)) for k,t in enumerate(tiles)]; W.save(sys.argv[1])
