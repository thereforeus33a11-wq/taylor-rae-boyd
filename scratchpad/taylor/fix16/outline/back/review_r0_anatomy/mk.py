import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
O=S+'/fix16/outline/back/review_r0_anatomy'
def load(k,v):
    if v=='v14': return Image.open(f'{S}/fix14/back/{k}_v14.png').convert('RGB')
    return Image.open(f'{S}/fix16/outline/back/{k}_v16outline.png').convert('RGB')
def crop_pair(k, box, scale, name, diff=True):
    a=load(k,'v14').crop(box); b=load(k,'v16').crop(box)
    w,h=a.size
    A=a.resize((w*scale,h*scale),Image.NEAREST); B=b.resize((w*scale,h*scale),Image.NEAREST)
    tiles=[A,B]
    if diff:
        d=np.abs(np.array(a).astype(int)-np.array(b).astype(int)).max(2)
        m=np.array(b).copy(); m[d>0]=(m[d>0]*0.4+np.array([255,0,255])*0.6).astype(np.uint8)
        tiles.append(Image.fromarray(m).resize((w*scale,h*scale),Image.NEAREST))
    W=sum(t.size[0] for t in tiles)+10*(len(tiles)-1); H=h*scale+24
    out=Image.new('RGB',(W,H),(255,255,255)); dr=ImageDraw.Draw(out)
    x=0
    labels=['v14','v16outline','changed(magenta)']
    for i,t in enumerate(tiles):
        out.paste(t,(x,24)); dr.text((x+4,4),f'{k} {labels[i]} {box} x{scale}',fill=(0,0,0)); x+=t.size[0]+10
    # grid ticks every 20px in source coords along top
    out.save(f'{O}/{name}.png')
    print(name, out.size)
if __name__=='__main__':
    k=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); sc=int(sys.argv[3]); name=sys.argv[4]
    diff = len(sys.argv)<6 or sys.argv[5]!='nodiff'
    crop_pair(k,box,sc,name,diff)
