import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/front'; R=D+'/review_r0_quality'
ims={}
def get(k,v):
    if (k,v) not in ims:
        p={'v14':f'{T}/fix14/front/{k}_v14.png','new':f'{D}/{k}_v16defs.png'}[v]
        ims[k,v]=Image.open(p).convert('RGB')
    return ims[k,v]
def sheet(name,box,S=4,kinds=('bare',),extra=True,grid=10):
    x0,y0,x1,y1=box; w,h=(x1-x0)*S,(y1-y0)*S
    cols=[]
    for k in kinds:
        a=get(k,'v14').crop(box); b=get(k,'new').crop(box)
        cols.append((f'{k} v14',a)); cols.append((f'{k} new',b))
        if extra:
            d=np.abs(np.array(a).astype(int)-np.array(b).astype(int)).sum(2)
            d=np.clip(d*3,0,255).astype(np.uint8)
            cols.append((f'{k} |diff|x3',Image.fromarray(d).convert('RGB')))
    W=len(cols)*(w+6); out=Image.new('RGB',(W,h+18),(255,255,255)); dr=ImageDraw.Draw(out)
    for i,(t,im) in enumerate(cols):
        z=im.resize((w,h),Image.NEAREST); zd=ImageDraw.Draw(z)
        if grid:
            for gx in range((x0//grid+1)*grid,x1,grid):
                zd.line([((gx-x0)*S,0),((gx-x0)*S,3)],fill=(0,160,255))
            for gy in range((y0//grid+1)*grid,y1,grid):
                zd.line([(0,(gy-y0)*S),(3,(gy-y0)*S)],fill=(0,160,255))
        out.paste(z,(i*(w+6),18)); dr.text((i*(w+6)+2,3),f'{t} {box}',fill=(200,0,0))
    out.save(f'{R}/{name}.png'); print(f'{R}/{name}.png',out.size)
if __name__=='__main__':
    name=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); S=int(sys.argv[3]); kinds=sys.argv[4].split(',')
    extra=len(sys.argv)<6 or sys.argv[5]!='noextra'
    sheet(name,box,S,kinds,extra)
