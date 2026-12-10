import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/fix16/outline/front/review_r0_smooth/crops/'
IM={'b14':S+'/fix14/front/bare_v14.png','b16':S+'/fix16/outline/front/bare_v16outline.png',
    'c14':S+'/fix14/front/clothed_v14.png','c16':S+'/fix16/outline/front/clothed_v16outline.png'}
cache={}
def get(k):
    if k not in cache: cache[k]=Image.open(IM[k]).convert('RGB')
    return cache[k]
def zoom(name,x0,y0,x1,y1,sc,keys):
    w=(x1-x0)*sc; h=(y1-y0)*sc; lab=16
    sh=Image.new('RGB',(len(keys)*(w+8),h+lab+12),(255,255,255)); d=ImageDraw.Draw(sh)
    for i,k in enumerate(keys):
        c=get(k).crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
        ox=i*(w+8); sh.paste(c,(ox,lab+6))
        for j in range(0,(x1-x0)+1):
            if (x0+j)%10==0: d.line([(ox+j*sc,lab),(ox+j*sc,lab+5)],fill=(0,0,0))
        d.text((ox+2,1),f'{k} x{x0}-{x1} y{y0}-{y1} {sc}x',fill=(200,0,0))
    # y ticks on left of first
    for j in range(0,(y1-y0)+1):
        if (y0+j)%10==0: d.line([(0,lab+6+j*sc),(4,lab+6+j*sc)],fill=(255,0,0))
    fn=R+name+'.png'; sh.save(fn); print(fn,sh.size)
if __name__=='__main__':
    name=sys.argv[1]; x0,y0,x1,y1,sc=map(int,sys.argv[2:7]); keys=sys.argv[7].split(',')
    zoom(name,x0,y0,x1,y1,sc,keys)
