import sys, os
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
OUT=T+'/fix16/face17/judge_onmodel'
src={
 'v14':T+'/fix14/front/{k}_v14.png',
 'v15face':T+'/fix15/front_face/{k}_v15face.png',
 'A':T+'/fix16/face17/A/{k}_v17face.png',
 'B':T+'/fix16/face17/B/{k}_v17face.png',
 'C':T+'/fix16/face17/C/{k}_v17face.png',
}
def font(s):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f,s)
    return ImageFont.load_default()
def sheet(tiles, cols, path, lab=22):
    w=max(t[1].width for t in tiles); h=max(t[1].height for t in tiles)
    rows=(len(tiles)+cols-1)//cols
    S=Image.new('RGB',(cols*(w+6),rows*(h+lab+6)),'white'); d=ImageDraw.Draw(S); f=font(lab-4)
    for i,(name,im) in enumerate(tiles):
        x=(i%cols)*(w+6); y=(i//cols)*(h+lab+6)
        d.text((x+2,y),name,fill='black',font=f); S.paste(im,(x,y+lab))
    S.save(path); print(path,S.size)
def crop(name,k,box,sc):
    im=Image.open(src[name].format(k=k)).convert('RGB').crop(box)
    return im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS if sc<1 else Image.NEAREST)
def og(fn,box,sc):
    im=Image.open(U+'/'+fn).convert('RGB').crop(box)
    return im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
