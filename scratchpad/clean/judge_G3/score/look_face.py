import sys
from PIL import Image, ImageDraw
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
o=Image.open(C+'/crops/c1_face.png').convert('RGB'); W,H=o.size[0]*2,o.size[1]*2
ims=[('orig',o.resize((W,H),Image.LANCZOS)),('G2',Image.open(C+'/trial_G/G2/c1_face_2x.png').convert('RGB')),('G3a',Image.open(C+'/trial_G3/G3a/c1_face_2x.png').convert('RGB')),('G3b',Image.open(C+'/trial_G3/G3b/c1_face_2x.png').convert('RGB'))]
def sheet(box,z,name):
    x0,y0,x1,y1=box; w,h=(x1-x0)*z,(y1-y0)*z
    s=Image.new('RGB',(4*w+5*8,h+30),'white'); d=ImageDraw.Draw(s)
    for i,(n,im) in enumerate(ims):
        s.paste(im.crop(box).resize((w,h),Image.NEAREST),(8+i*(w+8),26)); d.text((8+i*(w+8),6),n,fill='black')
    s.save(f'{C}/judge_G3/score/look/{name}.png')
sheet((0,0,W,H),1,'c1_full_2x')
for b,n in [((0,0,W//2,H//2),'q_tl'),((W//2,0,W,H//2),'q_tr'),((0,H//2,W//2,H),'q_bl'),((W//2,H//2,W,H),'q_br')]:
    sheet(b,2,'c1_4x_'+n)
