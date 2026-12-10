import sys, numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
O=S+'/fix16/outline/back/review_r0_anatomy/r1'
_c={}
def load(k,v):
    key=(k,v)
    if key not in _c:
        p = f'{S}/fix14/back/{k}_v14.png' if v=='v14' else f'{S}/fix16/outline/back/{k}_v16outline.png'
        _c[key]=Image.open(p).convert('RGB')
    return _c[key]
def sheet(k, box, scale, name, diff=True, grid=20):
    a=load(k,'v14').crop(box); b=load(k,'v16').crop(box)
    w,h=a.size
    tiles=[a,b]
    if diff:
        d=np.abs(np.array(a).astype(int)-np.array(b).astype(int)).max(2)
        m=np.array(b).copy(); m[d>0]=(m[d>0]*0.5+np.array([255,0,255])*0.5).astype(np.uint8)
        tiles.append(Image.fromarray(m))
    tiles=[t.resize((w*scale,h*scale),Image.LANCZOS if scale<=2 else Image.NEAREST) for t in tiles]
    W=sum(t.size[0] for t in tiles)+8*(len(tiles)-1); H=h*scale+18
    out=Image.new('RGB',(W,H),(255,255,255)); dr=ImageDraw.Draw(out)
    x=0; labels=['v14','v16','diff']
    for i,t in enumerate(tiles):
        out.paste(t,(x,18))
        # tick marks every grid px
        for gx in range((box[0]//grid+1)*grid, box[2], grid):
            X=x+(gx-box[0])*scale; dr.line([(X,14),(X,18)],fill=(255,0,0))
        for gy in range((box[1]//grid+1)*grid, box[3], grid):
            Y=18+(gy-box[1])*scale; dr.line([(x,Y),(x+4,Y)],fill=(255,0,0))
        dr.text((x+2,2),f'{k} {labels[i]} {box} x{scale}',fill=(0,0,0)); x+=t.size[0]+8
    out.save(f'{O}/{name}.png'); print(name,out.size)
if __name__=='__main__':
    k=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); sc=int(sys.argv[3]); name=sys.argv[4]
    diff = not (len(sys.argv)>5 and sys.argv[5]=='nodiff')
    sheet(k,box,sc,name,diff)
