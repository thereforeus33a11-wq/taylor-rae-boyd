# Rig plate copies (never touches rig_him): 
#  rig_plate_detailed.png    = the neutral face plate at 2x (from the 2x aligned neutral head, plate alpha x2), with the
#                              brow barbell, septum and both vampire bites re-rendered at native 2x from the same model outputs.
#  rig_plate_detailed_1x.png = drop-in copy of rig/plates/neutral.png (256x288) with the same 4 pieces from front_detailed.png.
#  rig_plate_compare.png     = mouth/brow strip: before 2x | after native 2x | after 1x plate shown at 2x.
import sys, json, cv2; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
import composite as C
RIG='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig_him'
PB=(720,224,976,512); HO=(525,40)
canon=load(CANON)
al=load(RIG+'/face/aligned/neutral.png')          # 1280x1280, canon = 525 + x/2, 40 + y/2
plate=np.asarray(Image.open(RIG+'/rig/plates/neutral.png')).astype(np.float32)
det1=load(M+'/front_detailed.png')
IDS=(1,2,3,4)
# ---- 2x native
img2=al.copy()
for p in C.PIECES:
    if p['id'] not in IDS: continue
    g=p['g']; x0,y0,x1,y1=GROUPS[g]
    mod8=C.model_at(g,p['tag'],C.S); mod2=C.model_at(g,p['tag'],2)
    m=C.piece_mask(p,canon,mod8,2)
    ax0,ay0=(x0-HO[0])*2,(y0-HO[1])*2
    c=al[ay0:ay0+(y1-y0)*2,ax0:ax0+(x1-x0)*2]
    mo=C.colour_fit(c,mod2,m,it=12)
    if p.get('warm'):
        Lm=mo@np.array([.299,.587,.114],np.float32); sat=mo.max(-1)-mo.min(-1)
        wgt=np.clip((150-Lm)/90,0,1)*(sat<40); mo=Lm[...,None]+(mo-Lm[...,None])*(1-wgt[...,None])+np.array([7.7,-3.3,-3.3])*wgt[...,None]
    reg=img2[ay0:ay0+(y1-y0)*2,ax0:ax0+(x1-x0)*2]
    img2[ay0:ay0+(y1-y0)*2,ax0:ax0+(x1-x0)*2]=reg*(1-m[...,None])+mo*m[...,None]
bx0,by0=(PB[0]-HO[0])*2,(PB[1]-HO[1])*2
rgb2=img2[by0:by0+(PB[3]-PB[1])*2,bx0:bx0+(PB[2]-PB[0])*2]
a2=cv2.resize(plate[...,3],(rgb2.shape[1],rgb2.shape[0]),interpolation=cv2.INTER_LINEAR)
out2=np.dstack([rgb2,a2])
Image.fromarray(np.clip(out2+0.5,0,255).astype(np.uint8),'RGBA').save(M+'/rig_plate_detailed.png',optimize=True)
# ---- 1x drop-in
p1=plate.copy(); sub=det1[PB[1]:PB[3],PB[0]:PB[2]]; can=canon[PB[1]:PB[3],PB[0]:PB[2]]
chg=np.abs(sub-can).max(-1)>0
# only the 4 plate pieces live inside the plate box (lobe hoops lie outside its alpha; keep them out explicitly)
info=json.load(open(M+'/diff_bboxes.json'))['pieces']
keep=np.zeros_like(chg)
for k in map(str,IDS):
    a,b,c_,d=info[k]['changed_bbox']; keep[b-PB[1]:d-PB[1]+1,a-PB[0]:c_-PB[0]+1]=True
chg&=keep
p1[...,:3][chg]=sub[chg]
Image.fromarray(np.clip(p1+0.5,0,255).astype(np.uint8),'RGBA').save(M+'/rig_plate_detailed_1x.png',optimize=True)
print('1x plate changed px',int(chg.sum()),'| plate rgb outside them identical:',bool((np.abs(p1[...,:3]-plate[...,:3]).max(-1)[~chg]==0).all()))
# ---- compare strip (mouth + brow), on a skin-grey backdrop
from PIL import ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
box=(800,296,940,490)   # canon px
def c2(I2,box): return I2[(box[1]-HO[1])*2:(box[3]-HO[1])*2,(box[0]-HO[0])*2:(box[2]-HO[0])*2]
before=c2(al,box); after=c2(img2,box)
one=cv2.resize(det1[box[1]:box[3],box[0]:box[2]],(before.shape[1],before.shape[0]),interpolation=cv2.INTER_LANCZOS4)
S=np.concatenate([before,np.full((before.shape[0],8,3),30.),after,np.full((before.shape[0],8,3),30.),one],1)
im=Image.fromarray(np.clip(S,0,255).astype(np.uint8)); T=Image.new('RGB',(im.width,im.height+24),(30,28,32)); T.paste(im,(0,24))
d=ImageDraw.Draw(T); w=before.shape[1]+8
for i,t in enumerate(['before (2x)','after, native 2x (plate)','after, 1x plate shown at 2x']): d.text((i*w+4,4),t,fill=(255,196,90),font=F)
T.save(M+'/rig_plate_compare.png',optimize=True); print('ok', out2.shape)
