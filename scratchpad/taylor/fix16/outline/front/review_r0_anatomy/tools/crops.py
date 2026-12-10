import sys, numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
O=S+'fix16/outline/front/review_r0_anatomy/'
P={'b14':S+'fix14/front/bare_v14.png','b16':S+'fix16/outline/front/bare_v16outline.png',
   'c14':S+'fix14/front/clothed_v14.png','c16':S+'fix16/outline/front/clothed_v16outline.png'}
I={k:Image.open(v).convert('RGB') for k,v in P.items()}
def sheet(name,box,scale=3,keys=('b14','b16','c14','c16'),grid=True):
    x0,y0,x1,y1=box
    w=(x1-x0)*scale; h=(y1-y0)*scale
    out=Image.new('RGB',(w*len(keys)+6*(len(keys)-1),h+22),'white')
    d=ImageDraw.Draw(out)
    for i,k in enumerate(keys):
        c=I[k].crop(box).resize((w,h),Image.NEAREST if scale>=4 else Image.LANCZOS)
        if grid:
            dd=ImageDraw.Draw(c)
            for gx in range((x0//20+1)*20,x1,20):
                dd.line([( (gx-x0)*scale,0),((gx-x0)*scale,4)],fill=(255,0,0))
                dd.text(((gx-x0)*scale+1,4),str(gx) if gx%40==0 else '',fill=(200,0,0))
            for gy in range((y0//20+1)*20,y1,20):
                dd.line([(0,(gy-y0)*scale),(4,(gy-y0)*scale)],fill=(255,0,0))
                dd.text((5,(gy-y0)*scale-5),str(gy) if gy%40==0 else '',fill=(200,0,0))
        out.paste(c,(i*(w+6),22))
        d.text((i*(w+6)+4,4),f'{k} {box}',fill=(0,0,0))
    out.save(O+name+'.png'); print(name,out.size)
if __name__=='__main__':
    import json
    for spec in json.loads(sys.argv[1]):
        sheet(spec[0],tuple(spec[1]),spec[2] if len(spec)>2 else 3, tuple(spec[3]) if len(spec)>3 else ('b14','b16','c14','c16'))
