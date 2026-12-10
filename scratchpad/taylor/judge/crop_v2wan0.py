import sys
from PIL import Image
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/front__wan-2-7-pro-edit__0.png'
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge/v2_front__wan-2-7-pro-edit__0.png/'
im=Image.open(src).convert('RGB')
# coords in original pixels (display*1.192)
crops={
 'face':(1000,10,1380,460,3),
 'eyes':(1080,180,1300,290,4),
 'mouth':(1100,270,1280,380,4),
 'visor':(1040,20,1360,200,3),
 'logo':(1200,440,1360,540,4),
 'waist':(990,740,1380,900,3),
 'knees':(1030,1180,1380,1420,3),
 'handL':(930,810,1020,1050,3),
 'handR':(1340,810,1440,1050,3),
 'feet':(990,1580,1390,1758,3),
 'torso':(990,370,1400,760,2),
 'navel':(1100,640,1240,760,4),
}
for k,(x0,y0,x1,y1,s) in crops.items():
    c=im.crop((x0,y0,x1,y1)); c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS); c.save(out+k+'.png')
print('ok')
