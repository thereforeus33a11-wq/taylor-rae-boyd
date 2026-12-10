import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/fix16/outline/back/review_r0_hunt'
def load(p): return Image.open(p).convert('RGB')
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
except: font=ImageFont.load_default()
def crop_pair(kind,x0,y0,x1,y1,scale=2,name=None,resample=Image.LANCZOS,maskov=True):
    a=load(f'{S}/fix14/back/{kind}_v14.png'); b=load(f'{S}/fix16/outline/back/{kind}_v16outline.png')
    m=np.array(Image.open(f'{S}/fix16/outline/back/{kind}_outline_change_mask.png'))>0
    w=(x1-x0)*scale; h=(y1-y0)*scale; M=36
    out=Image.new('RGB',(M+w+10+w+10+ (w//4 if maskov else 0)+10, M+h+4),(255,255,255))
    d=ImageDraw.Draw(out)
    for i,im in enumerate([a,b]):
        ox=M+i*(w+10)
        out.paste(im.crop((x0,y0,x1,y1)).resize((w,h),resample),(ox,M))
        d.text((ox+2,0),('v14 ' if i==0 else 'v16 ')+kind,fill=(200,0,0),font=font)
        for x in range((x0//25+1)*25,x1,25):
            X=ox+(x-x0)*scale; L=8 if x%50==0 else 4
            d.line([(X,M-L),(X,M-1)],fill=(0,0,0))
            if x%50==0: d.text((X-12,M-22),str(x),fill=(0,0,180),font=font)
    for y in range((y0//25+1)*25,y1,25):
        Y=M+(y-y0)*scale; L=8 if y%50==0 else 4
        d.line([(M-L,Y),(M-1,Y)],fill=(0,0,0))
        if y%50==0: d.text((0,Y-6),str(y),fill=(0,0,180),font=font)
    if maskov:
        # small change mask thumbnail (diff map) at 0.5*scale
        diff=np.abs(np.array(a).astype(int)-np.array(b).astype(int)).max(2)[y0:y1,x0:x1]
        mm=m[y0:y1,x0:x1]
        th=np.zeros((y1-y0,x1-x0,3),np.uint8)+255
        th[mm]=(200,200,255); th[diff>0]=(255,0,0)
        t=Image.fromarray(th).resize((w//4*1,h//4*1) if False else ((x1-x0)*scale//4,(y1-y0)*scale//4),Image.NEAREST)
        out.paste(t,(M+2*(w+10),M))
    if name is None: name=f'{kind}_{x0}_{y0}_{x1}_{y1}_x{scale}.png'
    p=os.path.join(R,name); out.save(p); return p
if __name__=='__main__':
    kind=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]) if len(sys.argv)>6 else 2
    rs=Image.NEAREST if (len(sys.argv)>7 and sys.argv[7]=='n') else Image.LANCZOS
    nm=sys.argv[8] if len(sys.argv)>8 else None
    print(crop_pair(kind,x0,y0,x1,y1,sc,nm,rs))
