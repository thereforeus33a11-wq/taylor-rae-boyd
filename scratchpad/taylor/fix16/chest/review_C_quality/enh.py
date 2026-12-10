import sys, numpy as np, cv2
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); out=sys.argv[7]; mode=sys.argv[8]
lo,hi=(float(sys.argv[9]),float(sys.argv[10])) if len(sys.argv)>10 else (150,240)
def L(p):
    a=np.array(Image.open(p).convert('RGB')).astype(np.float32)
    return a
A=L(S+f'/fix14/front/{k}_v14.png'); B=L(S+f'/fix16/chest/C/{k}_v16chest.png')
def proc(a):
    y=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    if mode=='hp':
        bl=cv2.GaussianBlur(y,(0,0),3)
        v=np.clip((y-bl)*8+128,0,255)
    else:
        v=np.clip((y-lo)/(hi-lo)*255,0,255)
    return v[y0:y1,x0:x1].astype(np.uint8)
a=Image.fromarray(proc(A)); b=Image.fromarray(proc(B))
w,h=a.size
a=a.resize((w*sc,h*sc),Image.NEAREST); b=b.resize((w*sc,h*sc),Image.NEAREST)
im=Image.new('RGB',(w*sc*2+10,h*sc+20),(255,0,255)); im.paste(a,(0,20)); im.paste(b,(w*sc+10,20))
d=ImageDraw.Draw(im); d.text((4,4),f'v14 {k} {mode} {x0},{y0}-{x1},{y1} x{sc}',fill=(0,0,0)); d.text((w*sc+14,4),'C',fill=(0,0,0))
g=10 if sc>=4 else 20
for off in (0,w*sc+10):
  for gx in range((x0//g+1)*g,x1,g):
    X=off+(gx-x0)*sc; d.line([(X,20),(X,24)],fill=(0,0,255)); d.text((X+1,22),str(gx),fill=(0,0,255))
  for gy in range((y0//g+1)*g,y1,g):
    Y=20+(gy-y0)*sc; d.line([(off,Y),(off+4,Y)],fill=(0,0,255)); d.text((off+5,Y-5),str(gy),fill=(0,0,255))
im.save(out)
