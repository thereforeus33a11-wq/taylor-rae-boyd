import sys
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body'
J=D+'/detail/v3/judge'
ims={'T5':D+'/tall5/T5.png','T6':D+'/detail/T6_E1.png','T7E1':D+'/detail/v3/T7_E1.png','T7E2':D+'/detail/v3/T7_E2.png'}
ims={k:Image.open(v).convert('RGB') for k,v in ims.items()}
def row(name,box,s,keys=('T5','T6','T7E1','T7E2')):
    tiles=[ims[k].crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s),Image.LANCZOS) for k in keys]
    w,h=tiles[0].size
    out=Image.new('RGB',(w*len(tiles)+8*(len(tiles)-1),h+20),(30,30,30))
    d=ImageDraw.Draw(out)
    for i,(k,t) in enumerate(zip(keys,tiles)):
        out.paste(t,(i*(w+8),20)); d.text((i*(w+8)+4,4),f'{k} {box} x{s}',fill=(255,255,0))
    out.save(J+'/'+name+'.jpg',quality=90)
for spec in sys.argv[1:]:
    n,b,s,*k=spec.split(':')
    box=tuple(int(v) for v in b.split(','))
    row(n,box,int(s),tuple(k[0].split(',')) if k else ('T5','T6','T7E1','T7E2'))
