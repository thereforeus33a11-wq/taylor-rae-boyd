# usage: crop.py kind x0 y0 x1 y1 scale name [amp]
import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/herright'; R=D+'/review_r2_quality/crops'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=int(sys.argv[6]); name=sys.argv[7]
amp=float(sys.argv[8]) if len(sys.argv)>8 else 4
b=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
c=np.array(Image.open(f'{D}/{k}_v16defs.png').convert('RGB'))
cb=b[y0:y1,x0:x1]; cc=c[y0:y1,x0:x1]
d=np.clip(255-(cb.astype(int)-cc.astype(int)).max(2)*amp,0,255).astype(np.uint8)
d=np.stack([d]*3,2)
tiles=[cb,cc,d]
w=(x1-x0)*s; h=(y1-y0)*s
out=Image.new('RGB',(w*3+20, h+16),(30,30,30))
dr=ImageDraw.Draw(out)
for i,t in enumerate(tiles):
    im=Image.fromarray(t).resize((w,h),Image.NEAREST)
    out.paste(im,(i*(w+10),16))
dr.text((2,2),f'{k} v14 | v16defs | diff x{amp:g}  ({x0},{y0})-({x1},{y1}) {s}x',fill=(255,255,0))
out.save(f'{R}/{name}.png'); print(f'{R}/{name}.png', out.size)
