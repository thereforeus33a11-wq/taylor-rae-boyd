import sys
from PIL import Image
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
for n in sys.argv[1].split(','):
    im = Image.open(V+n+'.png').convert('RGB'); W,H=im.size
    L = im.crop((int(0.20*W),int(0.46*H),int(0.34*W),int(0.62*H)))
    R = im.crop((int(0.66*W),int(0.46*H),int(0.80*W),int(0.62*H)))
    out = Image.new('RGB',(L.width+R.width+10,L.height),(255,255,255))
    out.paste(L,(0,0)); out.paste(R,(L.width+10,0))
    out = out.resize((out.width*2,out.height*2),Image.LANCZOS)
    out.save(f'{n}_hands2.png')
