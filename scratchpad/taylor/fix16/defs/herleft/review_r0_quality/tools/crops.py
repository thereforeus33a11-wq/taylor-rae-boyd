import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
H=T+'fix16/defs/herleft/'; R=H+'review_r0_quality/'
def load(p): return np.array(Image.open(p).convert('RGB'))
def stretch(a, lo, hi):
    a=a.astype(float); return np.clip((a-lo)/(hi-lo)*255,0,255).astype(np.uint8)
def tile(arr, s):
    return Image.fromarray(arr).resize((arr.shape[1]*s, arr.shape[0]*s), Image.NEAREST)
def label(im, txt):
    d=ImageDraw.Draw(im); d.rectangle([0,0,len(txt)*7+6,14],fill=(255,255,255)); d.text((3,1),txt,fill=(0,0,0)); return im
def sheet(kind, box, s, name, enh=True):
    x0,y0,x1,y1=box
    b=load(T+f'fix14/herleft/{kind}_v14.png')[y0:y1,x0:x1]
    c=load(H+f'{kind}_v16defs.png')[y0:y1,x0:x1]
    d=np.abs(b.astype(int)-c.astype(int)).max(-1)
    dv=np.clip(d*4,0,255).astype(np.uint8); dv=np.stack([dv]*3,-1)
    panels=[label(tile(b,s),f'v14 {kind} {s}x'),label(tile(c,s),'v16defs'),label(tile(dv,s),'|diff|x4')]
    if enh:
        lb=b.mean(-1); lo=np.percentile(lb,2); hi=np.percentile(lb,99.5)
        panels.append(label(tile(stretch(b,lo,hi),s),'v14 stretched'))
        panels.append(label(tile(stretch(c,lo,hi),s),'v16 stretched'))
    W=sum(p.width for p in panels)+4*(len(panels)-1); Hh=panels[0].height+14
    out=Image.new('RGB',(W,Hh),(128,128,128)); x=0
    for p in panels: out.paste(p,(x,0)); x+=p.width+4
    ImageDraw.Draw(out).text((3,Hh-12),f'{name} box x{x0}-{x1} y{y0}-{y1}',fill=(255,255,0))
    out.save(R+f'{name}_{kind}.png'); print(R+f'{name}_{kind}.png', out.size)
if __name__=='__main__':
    kind=sys.argv[1]; name=sys.argv[2]; box=tuple(int(v) for v in sys.argv[3].split(',')); s=int(sys.argv[4])
    enh = len(sys.argv)<6 or sys.argv[5]!='noenh'
    sheet(kind, box, s, name, enh)
