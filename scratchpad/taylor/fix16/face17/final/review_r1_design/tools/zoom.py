import sys
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
OUT=T+'fix16/face17/final/review_r1_design/'
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
SRC={'v17c':T+'fix16/face17/final/clothed_v17face.png','v17b':T+'fix16/face17/final/bare_v17face.png',
     'v14c':T+'fix14/front/clothed_v14.png','v14b':T+'fix14/front/bare_v14.png',
     'v15c':T+'fix15/front_face/clothed_v15face.png','v15b':T+'fix15/front_face/bare_v15face.png',
     'r0c':T+'fix16/face17/final/prev_r0/clothed_v17face.png','r0b':T+'fix16/face17/final/prev_r0/bare_v17face.png'}
def zoom(name, box, keys, s, cols=2, grid_step=None):
    tiles=[]
    for k in keys:
        im=Image.open(SRC[k]).convert('RGB').crop(box)
        im=im.resize((im.width*s, im.height*s), Image.NEAREST)
        d=ImageDraw.Draw(im)
        if grid_step:
            for gx in range((box[0]//grid_step+1)*grid_step, box[2], grid_step):
                d.line(((gx-box[0])*s,0,(gx-box[0])*s,8),fill=(0,120,255),width=2); d.text(((gx-box[0])*s+2,8),str(gx),fill=(0,90,255),font=FONT)
            for gy in range((box[1]//grid_step+1)*grid_step, box[3], grid_step):
                d.line((0,(gy-box[1])*s,8,(gy-box[1])*s),fill=(0,120,255),width=2); d.text((10,(gy-box[1])*s-7),str(gy),fill=(0,90,255),font=FONT)
        t='%s %s %dx'%(k,box,s); w=d.textlength(t,font=FONT); d.rectangle((im.width-w-8,0,im.width,18),fill=(255,255,255)); d.text((im.width-w-4,2),t,fill=(0,0,0),font=FONT)
        tiles.append(im)
    W,H=tiles[0].size; rows=(len(tiles)+cols-1)//cols
    sh=Image.new('RGB',(cols*(W+6),rows*(H+6)),(255,255,255))
    for i,t in enumerate(tiles): sh.paste(t,((i%cols)*(W+6),(i//cols)*(H+6)))
    sh.save(OUT+name)
if __name__=='__main__':
    import json
    zoom(sys.argv[1], tuple(json.loads(sys.argv[2])), sys.argv[3].split(','), int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv)>5 else 2, int(sys.argv[6]) if len(sys.argv)>6 else None)
