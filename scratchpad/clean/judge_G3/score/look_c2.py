from PIL import Image, ImageDraw
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
o=Image.open(C+'/crops/c2_ears_choker.png').convert('RGB'); W,H=o.size[0]*2,o.size[1]*2
ims=[('orig',o.resize((W,H),Image.LANCZOS)),('G2',Image.open(C+'/trial_G/G2/c2_ears_choker_2x.png').convert('RGB')),('G3b',Image.open(C+'/trial_G3/G3b/c2_ears_choker_2x.png').convert('RGB'))]
box=(100,0,460,200); z=2; w,h=(box[2]-box[0])*z,(box[3]-box[1])*z
s=Image.new('RGB',(w,3*h+3*24),'white'); d=ImageDraw.Draw(s)
for i,(n,im) in enumerate(ims):
    y=i*(h+24); d.text((4,y+4),n,fill='black'); s.paste(im.crop(box).resize((w,h),Image.NEAREST),(0,y+24))
s.save(C+'/judge_G3/score/look/c2_mouth_4x.png')
