import sys
from PIL import Image, ImageDraw, ImageFont
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
SRC={'c':B+'fix16/face17/final/clothed_v17face.png','b':B+'fix16/face17/final/bare_v17face.png',
'c14':B+'fix14/front/clothed_v14.png','b14':B+'fix14/front/bare_v14.png',
'c15':B+'fix15/front_face/clothed_v15face.png','b15':B+'fix15/front_face/bare_v15face.png',
'c15r2':B+'fix15/front_face/clothed_v15face_r2.png','b15r2':B+'fix15/front_face/bare_v15face_r2.png',
'c1':B+'fix16/face17/final/prev_r1/clothed_v17face.png','b1':B+'fix16/face17/final/prev_r1/bare_v17face.png'}
def font(s=14):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
    except: return ImageFont.load_default()
def crop(key,x0,y0,x1,y1,s,grid=0,label=None):
    im=Image.open(SRC.get(key,key)).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=4 else Image.LANCZOS)
    d=ImageDraw.Draw(im)
    if grid:
        f=font(10)
        for gx in range((x0//grid+1)*grid,x1,grid):
            X=(gx-x0)*s; d.line([(X,0),(X,im.height)],fill=(0,160,255),width=1); d.text((X+2,2),str(gx),fill=(0,0,255),font=f)
        for gy in range((y0//grid+1)*grid,y1,grid):
            Y=(gy-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(0,160,255),width=1); d.text((2,Y+2),str(gy),fill=(0,0,255),font=f)
    if label:
        d.rectangle([0,im.height-18,len(label)*9,im.height],fill='white'); d.text((2,im.height-17),label,fill='black',font=font(13))
    return im
def row(ims,gap=6):
    W=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims)
    o=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+gap
    return o
def col(ims,gap=6):
    W=max(i.width for i in ims); H=sum(i.height for i in ims)+gap*(len(ims)-1)
    o=Image.new('RGB',(W,H),'white'); y=0
    for i in ims: o.paste(i,(0,y)); y+=i.height+gap
    return o
if __name__=='__main__':
    # usage: z.py out keys x0 y0 x1 y1 s grid
    out=sys.argv[1]; keys=sys.argv[2].split(','); x0,y0,x1,y1,s,g=map(int,sys.argv[3:9])
    row([crop(k,x0,y0,x1,y1,s,g,k) for k in keys]).save(out)
