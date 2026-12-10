import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/census/'
imgs={'C':Image.open(B+'clothed_v14.png').convert('RGB'),'B':Image.open(B+'bare_v14.png').convert('RGB')}
try:
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
except Exception:
    font=ImageFont.load_default()
def tile(im,x0,y0,w,h,s,label):
    c=im.crop((x0,y0,x0+w,y0+h)).resize((w*s,h*s),Image.NEAREST if s>=4 else Image.LANCZOS)
    M=34
    out=Image.new('RGB',(w*s+M,h*s+M+14),(255,255,255))
    out.paste(c,(M,M+14))
    d=ImageDraw.Draw(out)
    d.text((2,1),label,fill=(0,0,0),font=font)
    step=10 if s>=2 else 20
    for x in range((x0//step+1)*step,x0+w,step):
        px=M+(x-x0)*s
        L=10 if x%50==0 else 4
        d.line([(px,M+14-L),(px,M+13)],fill=(255,0,0) if x%50==0 else (0,0,0))
        if x%50==0: d.text((px-12,15),str(x),fill=(200,0,0),font=font)
    for y in range((y0//step+1)*step,y0+h,step):
        py=M+14+(y-y0)*s
        L=10 if y%50==0 else 4
        d.line([(M-L,py),(M-1,py)],fill=(255,0,0) if y%50==0 else (0,0,0))
        if y%50==0: d.text((0,py-6),str(y),fill=(200,0,0),font=font)
    return out
def sheet(x0,y0,w,h,s,name,which='CB'):
    ts=[tile(imgs[k],x0,y0,w,h,s,f'{k} x{x0}-{x0+w} y{y0}-{y0+h} @{s}x') for k in which]
    W=sum(t.width for t in ts)+6*(len(ts)-1); H=max(t.height for t in ts)
    sh=Image.new('RGB',(W,H),(255,255,255)); x=0
    for t in ts: sh.paste(t,(x,0)); x+=t.width+6
    sh.save(O+name)
    print(O+name, sh.size)
if __name__=='__main__':
    a=sys.argv[1:]
    sheet(int(a[0]),int(a[1]),int(a[2]),int(a[3]),int(a[4]),a[5],a[6] if len(a)>6 else 'CB')
