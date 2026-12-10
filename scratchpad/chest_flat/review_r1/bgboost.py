import numpy as np, sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
v=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); out=sys.argv[3]
ims=[]
for p in [f'{S}/venice_help/turnaround/final/clothed_{v}.png',f'{S}/chest_flat/final/clothed_{v}.png']:
    L=np.asarray(Image.open(p).convert('L').crop(box)).astype(float)
    m=np.median(L[L>150])
    x=np.clip((L-m)*8+128,0,255).astype('uint8'); ims.append(Image.fromarray(x))
w,h=ims[0].size; c=Image.new('L',(2*w+10,h),255); c.paste(ims[0],(0,0)); c.paste(ims[1],(w+10,0)); c=c.resize((int(c.width*1.5),int(c.height*1.5))); c.save(out)
