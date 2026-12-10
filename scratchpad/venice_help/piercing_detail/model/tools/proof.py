# Prove nothing else changed: diff mask (canon vs front_detailed), changed bbox per piece, all changes inside piece ROIs.
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from scipy import ndimage as ndi
from PIL import ImageDraw, ImageFont
A=load(CANON); B=load(M+'/front_detailed.png')
D=np.abs(A-B).max(-1)
ch=D>0
P=json.load(open(M+'/tools/pieces_final.json'))
info=json.load(open(M+'/work/pieces_info.json'))
# assign each changed pixel to the piece whose mask bbox contains it
own=np.zeros(ch.shape,np.int16)
for k,v in info.items():
    x0,y0,x1,y1=v['bbox']; sub=own[y0:y1+1,x0:x1+1]; sub[(sub==0)&ch[y0:y1+1,x0:x1+1]]=int(k)
out={}
for k,v in sorted(info.items(),key=lambda t:int(t[0])):
    ys,xs=np.nonzero(own==int(k))
    d=D[own==int(k)]
    out[k]=dict(name=v['name'],sample=v['tag'],changed_bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
                changed_px=int(len(xs)),changed_px_over_8=int((d>8).sum()),max_diff=int(d.max()))
stray=int((ch&(own==0)).sum())
tot=int(ch.sum())
res=dict(total_changed_px=tot,changed_outside_piece_boxes=stray,image_px=int(ch.size),pieces=out)
json.dump(res,open(M+'/diff_bboxes.json','w'),indent=1)
# full-size diff mask (white = changed) + labelled boxes, and a zoomed head/navel view
mask=(ch*255).astype(np.uint8)
Image.fromarray(mask).save(M+'/diff_mask.png',optimize=True)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
def panel(box,z):
    x0,y0,x1,y1=box
    g=(A[y0:y1,x0:x1]@np.array([.299,.587,.114]))*0.35+20
    rgb=np.stack([g,g,g],-1); m=ch[y0:y1,x0:x1]
    rgb[m]=np.array([255,60,60])*0.85+rgb[m]*0.15
    im=Image.fromarray(rgb.astype(np.uint8)).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST); d=ImageDraw.Draw(im)
    for k,v in out.items():
        a,b,c,e=v['changed_bbox']
        if a>=x0 and c<x1 and b>=y0 and e<y1:
            d.rectangle(((a-x0)*z-1,(b-y0)*z-1,(c+1-x0)*z,(e+1-y0)*z),outline=(255,210,90))
            d.text(((a-x0)*z,(b-y0)*z-15),'#'+k,fill=(255,210,90),font=F)
    return im
h=panel((660,280,1040,490),3); n=panel((770,940,900,1030),3)
S=Image.new('RGB',(h.width+n.width+20,max(h.height,n.height)+40),(20,20,22)); S.paste(h,(0,40)); S.paste(n,(h.width+20,40))
ImageDraw.Draw(S).text((6,8),'Changed pixels (red) vs canon, x3. Yellow = changed bbox per piece. Changed outside the piece boxes: %d px. Total changed: %d of %d px.'%(stray,tot,ch.size),fill=(235,232,236),font=F)
S.save(M+'/diff_view.png',optimize=True)
print(json.dumps(res,indent=0))
