import numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/measure/work/'
def grid(name, box, step=20, scale=1.0, out=None):
    im=Image.open(T+name).convert('RGB').crop(box)
    if scale!=1.0: im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    x0,y0=box[0],box[1]
    for y in range((y0//step+1)*step, box[3], step):
        yy=(y-y0)*scale
        col=(0,160,255) if y%100 else (255,0,0)
        d.line([(0,yy),(im.width,yy)],fill=col,width=1)
        d.text((2,yy-10),str(y),fill=col)
    for x in range((x0//step+1)*step, box[2], step):
        xx=(x-x0)*scale
        col=(0,160,255) if x%100 else (255,0,0)
        d.line([(xx,0),(xx,im.height)],fill=col,width=1)
        if x%100==0: d.text((xx+2,2),str(x),fill=col)
    im.save(O+(out or name.replace('.png','_grid.png')))
import sys
grid('clothed_front.png',(640,180,1060,640),step=20,scale=1.0,out='front_face_grid.png')
grid('clothed_hisleft.png',(560,40,1100,640),step=20,scale=1.0,out='hisleft_head_grid.png')
