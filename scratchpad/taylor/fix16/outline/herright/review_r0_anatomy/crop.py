import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herright'
R=H+'/review_r0_anatomy'
SRC={
 'b14':S+'/fix14/herright/bare_v14.png','b16':H+'/bare_v16outline.png',
 'c14':S+'/fix14/herright/clothed_v14.png','c16':H+'/clothed_v16outline.png',
}
cache={}
def get(k):
    if k not in cache: cache[k]=Image.open(SRC[k]).convert('RGB')
    return cache[k]
def crop(name, keys, box, scale, grid=20):
    x0,y0,x1,y1=box
    tiles=[]
    for k in keys:
        if k.startswith('d:'):
            a,b=k[2:].split(',')
            A=np.array(get(a).crop(box)).astype(int); B=np.array(get(b).crop(box)).astype(int)
            d=np.abs(A-B).max(2); im=Image.fromarray(np.clip(d*4,0,255).astype(np.uint8)).convert('RGB')
        else:
            im=get(k).crop(box)
        im=im.resize(((x1-x0)*scale,(y1-y0)*scale),Image.NEAREST)
        dr=ImageDraw.Draw(im)
        for gx in range((x0//grid+1)*grid, x1, grid):
            X=(gx-x0)*scale; dr.line([(X,0),(X,6)],fill=(255,0,255)); dr.text((X+1,6),str(gx),fill=(255,0,255))
        for gy in range((y0//grid+1)*grid, y1, grid):
            Y=(gy-y0)*scale; dr.line([(0,Y),(6,Y)],fill=(255,0,255)); dr.text((7,Y-5),str(gy),fill=(255,0,255))
        dr.text((4,(y1-y0)*scale-14),k,fill=(0,0,255))
        tiles.append(im)
    W=sum(t.size[0] for t in tiles)+4*(len(tiles)-1); Hh=tiles[0].size[1]
    out=Image.new('RGB',(W,Hh),(255,255,255)); x=0
    for t in tiles: out.paste(t,(x,0)); x+=t.size[0]+4
    out.save(R+'/'+name+'.png'); print(R+'/'+name+'.png', out.size)
if __name__=='__main__':
    name=sys.argv[1]; keys=sys.argv[2].split(';'); box=tuple(int(v) for v in sys.argv[3].split(',')); sc=int(sys.argv[4]); grid=int(sys.argv[5]) if len(sys.argv)>5 else 20
    crop(name,keys,box,sc,grid)
