from PIL import Image, ImageDraw
import numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/'
FS={'front':S+'final/clothed_front.png','hisleft':S+'final/clothed_hisleft.png','hisright':S+'final/clothed_hisright.png','back':S+'final/clothed_back.png',
'front_v2':S+'v2/final/clothed_front_v2.png','hisleft_v2':S+'v2/final/clothed_hisleft_v2.png','hisright_v2':S+'v2/final/clothed_hisright_v2.png'}
_c={}
def img(k):
    if k not in _c: _c[k]=Image.open(FS[k]).convert('RGB')
    return _c[k]
def arr(k): return np.asarray(img(k)).astype(int)
def crop(k,box,scale=1.0):
    c=img(k).crop(box)
    if scale!=1.0: c=c.resize((int(c.width*scale),int(c.height*scale)),Image.LANCZOS if scale<1 else Image.NEAREST)
    return c
def strip(items,out,pad=6,label=True):
    ims=[it[1] for it in items]
    H=max(i.height for i in ims)+(16 if label else 0); W=sum(i.width for i in ims)+pad*(len(ims)+1)
    S2=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(S2); x=pad
    for name,i in items:
        S2.paste(i,(x,16 if label else 0)); 
        if label: d.text((x,2),name,fill=(0,0,0))
        x+=i.width+pad
    S2.save(out); return S2.size
def gridcrop(k,box,s=4,step=10,col=(0,160,255)):
    c=img(k).crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s),Image.NEAREST)
    d=ImageDraw.Draw(c)
    for x in range((box[0]//step+1)*step,box[2],step):
        X=(x-box[0])*s; d.line([(X,0),(X,4)],fill=col); d.line([(X,c.height-5),(X,c.height)],fill=col)
        if x%50==0: d.text((X+1,5),str(x),fill=col)
    for y in range((box[1]//step+1)*step,box[3],step):
        Y=(y-box[1])*s; d.line([(0,Y),(4,Y)],fill=col); d.line([(c.width-5,Y),(c.width,Y)],fill=col)
        if y%50==0: d.text((5,Y+1),str(y),fill=col)
    return c
