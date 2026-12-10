import numpy as np, sys, json
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'; R=H+'/review_r2_quality/rq'
IM={}
def img(k,which):
    key=(k,which)
    if key not in IM:
        p={'v14':f'{T}/fix14/herleft/{k}_v14.png','new':f'{H}/{k}_v16defs.png'}[which]
        IM[key]=np.array(Image.open(p).convert('RGB'))
    return IM[key]
try:
    FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
except Exception:
    FONT=ImageFont.load_default()
def up(a,s): return np.kron(a,np.ones((s,s,1),dtype=a.dtype)) if a.ndim==3 else np.kron(a,np.ones((s,s),dtype=a.dtype))
def panel(k,box,s,mode):
    x0,y0,x1,y1=box
    if mode=='v14': a=img(k,'v14')[y0:y1,x0:x1]
    elif mode=='new': a=img(k,'new')[y0:y1,x0:x1]
    elif mode=='diff':
        d=np.abs(img(k,'new')[y0:y1,x0:x1].astype(int)-img(k,'v14')[y0:y1,x0:x1].astype(int)).max(2)
        g=np.clip(255-d*6,0,255).astype(np.uint8); a=np.stack([g,g,g],2)
        # mark changed pixels lightened in blue
    elif mode=='enh':  # local contrast stretch of new, same stretch as v14 enh
        a0=img(k,'new')[y0:y1,x0:x1].astype(float); b0=img(k,'v14')[y0:y1,x0:x1].astype(float)
        lo=np.percentile(b0,2); hi=np.percentile(b0,98)
        a=np.clip((a0-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
    elif mode=='enh14':
        b0=img(k,'v14')[y0:y1,x0:x1].astype(float)
        lo=np.percentile(b0,2); hi=np.percentile(b0,98)
        a=np.clip((b0-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
    return up(a,s)
def sheet(name,rows,s,modes=('v14','new','diff')):
    """rows: list of (kind,box,label)"""
    tiles=[]
    for k,box,lab in rows:
        ps=[panel(k,box,s,m) for m in modes]
        h=ps[0].shape[0]
        gap=np.full((h,6,3),255,np.uint8)
        row=ps[0]
        for p in ps[1:]: row=np.concatenate([row,gap,p],1)
        hdr=Image.new('RGB',(row.shape[1],20),'white'); d=ImageDraw.Draw(hdr)
        d.text((2,2),f'{k} {lab} box {box} @{s}x  [{" | ".join(modes)}]',fill=(0,0,0),font=FONT)
        tiles.append(np.concatenate([np.array(hdr),row],0))
    W=max(t.shape[1] for t in tiles)
    tiles=[np.concatenate([t,np.full((t.shape[0],W-t.shape[1],3),255,np.uint8)],1) for t in tiles]
    out=np.concatenate([np.concatenate([t,np.full((8,W,3),255,np.uint8)],0) for t in tiles],0)
    Image.fromarray(out).save(f'{R}/crops/{name}.png'); print(name,out.shape)
if __name__=='__main__':
    spec=json.loads(sys.argv[1])
    sheet(spec['name'],[tuple(r) for r in spec['rows']],spec['s'],tuple(spec.get('modes',['v14','new','diff'])))
