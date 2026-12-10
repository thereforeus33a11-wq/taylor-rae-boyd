import numpy as np, sys, json
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'; R=H+'/review_r1_quality'
def load(k):
    b=np.asarray(Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB'))
    c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
    return b,c
def enh(a,lo,hi):
    a=a.astype(float); return np.clip((a-lo)/(hi-lo)*255,0,255).astype(np.uint8)
def sheet(name,k,box,z=4,panels=('base','comp','enh_base','enh_comp','diff'),grid=None):
    b,c=load(k)
    x0,y0,x1,y1=box
    bb=b[y0:y1,x0:x1]; cc=c[y0:y1,x0:x1]
    L=bb.astype(float)@[0.299,0.587,0.114]
    lo=np.percentile(L,2)-10; hi=np.percentile(L,99.5)
    d=np.abs(bb.astype(int)-cc.astype(int)).max(-1)
    dv=np.clip(d*8,0,255).astype(np.uint8)
    P={'base':bb,'comp':cc,'enh_base':enh(bb,lo,hi),'enh_comp':enh(cc,lo,hi),'diff':np.stack([dv]*3,-1)}
    ims=[Image.fromarray(P[p]).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST) for p in panels]
    W,Hh=ims[0].size
    out=Image.new('RGB',(len(ims)*(W+8),Hh+16),'white')
    dr=ImageDraw.Draw(out)
    for i,(p,im) in enumerate(zip(panels,ims)):
        if grid:
            g=ImageDraw.Draw(im)
            for gx in range((x0//grid+1)*grid,x1,grid):
                g.line([((gx-x0)*z,0),((gx-x0)*z,4)],fill=(0,0,255))
            for gy in range((y0//grid+1)*grid,y1,grid):
                g.line([(0,(gy-y0)*z),(4,(gy-y0)*z)],fill=(0,0,255))
        out.paste(im,(i*(W+8),16))
        dr.text((i*(W+8)+2,2),f'{k} {p} {box} {z}x',fill='black')
    out.save(f'{R}/{name}.png'); print(name,out.size)
if __name__=='__main__':
    spec=json.loads(sys.argv[1])
    for s in spec:
        sheet(s['name'],s.get('k','bare'),tuple(s['box']),s.get('z',4),tuple(s.get('panels',('base','comp','enh_comp','diff'))),s.get('grid',10))
