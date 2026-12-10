import numpy as np, glob, json
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(f): return Image.open(glob.glob(D+f+'*')[0]).convert('RGB')
m=json.load(open('c2_fine.json'))
P={'p1':load('9a2d88df'),'p3':load('f0e82b9e'),'p2':load('33a7fbe2').resize((2459,4322),Image.BICUBIC)}
tiles=[]
for f in ['e588cf40','e0ecdde0','12798f63','7570699c','682ff3a1','6df88b20']:
    v=m[f]; c=load(f); s=v['scale']; ox,oy=v['offset']
    box=(ox,oy,ox+s*c.width,oy+s*c.height)
    pc=P[v['page']].crop(tuple(int(round(b)) for b in box))
    H=360
    a=c.resize((int(c.width*H/c.height),H)); b=pc.resize((int(pc.width*H/pc.height),H))
    t=Image.new('RGB',(a.width+b.width+10,H),'white'); t.paste(a,(0,0)); t.paste(b,(a.width+10,0)); tiles.append(t)
W=max(t.width for t in tiles)
can=Image.new('RGB',(W*2+10,(360+10)*3),'white')
for i,t in enumerate(tiles): can.paste(t,((i%2)*(W+10),(i//2)*370))
can.save('c2_side.jpg',quality=85); print(can.size)
