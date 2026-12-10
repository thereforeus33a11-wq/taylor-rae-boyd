import sys, os
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
F=S+'/fix16/face17'
SRC={
 'v14':S+'/fix14/front/clothed_v14.png','v14b':S+'/fix14/front/bare_v14.png',
 'v15':S+'/fix15/front_face/clothed_v15face.png','v15b':S+'/fix15/front_face/bare_v15face.png',
 'A':F+'/A/clothed_v17face.png','Ab':F+'/A/bare_v17face.png',
 'B':F+'/B/clothed_v17face.png','Bb':F+'/B/bare_v17face.png',
 'C':F+'/C/clothed_v17face.png','Cb':F+'/C/bare_v17face.png',
 'v16':S+'/fix16/front/clothed_v16face.png',
}
_cache={}
def img(k):
    if k not in _cache: _cache[k]=Image.open(SRC[k]).convert('RGB')
    return _cache[k]
def font(sz=16):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def row(keys, box, scale, out, labels=None, resample=Image.NEAREST, grid=False):
    x0,y0,x1,y1=box; w=(x1-x0)*scale; h=(y1-y0)*scale
    pad=6; th=22
    sheet=Image.new('RGB',(len(keys)*(w+pad)+pad, h+th+pad),(40,40,40))
    d=ImageDraw.Draw(sheet); f=font(15)
    for i,k in enumerate(keys):
        c=img(k).crop(box).resize((w,h),resample)
        X=pad+i*(w+pad); sheet.paste(c,(X,th))
        d.text((X+2,3),(labels[i] if labels else k)+f'  {box} x{scale}',fill=(255,255,0),font=f)
    sheet.save(out); print(out, sheet.size)
if __name__=='__main__':
    keys=sys.argv[1].split(','); box=tuple(int(v) for v in sys.argv[2].split(',')); sc=int(sys.argv[3]); out=sys.argv[4]
    row(keys,box,sc,out)
