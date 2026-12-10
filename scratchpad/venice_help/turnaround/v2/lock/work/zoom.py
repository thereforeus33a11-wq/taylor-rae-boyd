import sys
from PIL import Image, ImageDraw
# zoom.py out scale x0 y0 x1 y1 img1 [img2 ...] : side by side crops, upscaled, with 10px grid ticks every 20px
out=sys.argv[1]; sc=int(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); imgs=sys.argv[7:]
w,h=(x1-x0)*sc,(y1-y0)*sc
S=Image.new('RGB',(w*len(imgs)+10*(len(imgs)-1),h+20),(255,255,255))
for i,f in enumerate(imgs):
    c=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST if sc>=4 else Image.LANCZOS)
    d=ImageDraw.Draw(c)
    for gx in range((x0//20+1)*20,x1,20):
        d.line([((gx-x0)*sc,0),((gx-x0)*sc,6)],fill=(0,200,0)); d.text(((gx-x0)*sc+1,6),str(gx),fill=(0,150,0))
    for gy in range((y0//20+1)*20,y1,20):
        d.line([(0,(gy-y0)*sc),(6,(gy-y0)*sc)],fill=(0,200,0)); d.text((7,(gy-y0)*sc-5),str(gy),fill=(0,150,0))
    S.paste(c,(i*(w+10),20)); ImageDraw.Draw(S).text((i*(w+10)+4,4),f.split('/')[-1],fill=(0,0,0))
S.save(out)
