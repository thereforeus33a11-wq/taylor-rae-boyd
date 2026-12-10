from PIL import Image
import sys
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/front__flux-3-image-edit__0.png'
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge/v2_front__flux-3-image-edit__0.png/'
im=Image.open(src).convert('RGB')
crops={
 'face':(640,60,1080,640,2),
 'eyes':(700,380,1020,520,3),
 'mouth':(780,500,960,640,3),
 'visor':(660,40,1060,320,2),
 'logo':(820,620,1120,780,3),
 'waist':(560,1000,1100,1240,2),
 'knees':(560,1500,1100,1900,2),
 'handL':(280,1080,480,1360,3),
 'handR':(1180,1080,1380,1360,3),
 'feet':(560,2180,1180,2512,2),
 'navel':(740,880,940,1060,3),
 'shoulders':(520,640,1140,900,2),
}
for k,(a,b,c,d,s) in crops.items():
    r=im.crop((a,b,c,d)); r=r.resize(((c-a)*s,(d-b)*s),Image.LANCZOS); r.save(out+k+'.png')
